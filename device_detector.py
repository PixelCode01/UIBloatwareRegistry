import importlib
import re
from typing import Optional, List

from core.adb_utils import (
    ADBCommandError,
    ADBNotFoundError,
    DeviceSelectionError,
    DeviceState,
    DEFAULT_TCPIP_PORT,
    activate_tcpip_mode,
    connect_wifi_device,
    is_wifi_serial,
    list_devices,
    pair_device,
    resolve_adb_path,
    run_command,
)


class DeviceDetector:
    # Values reported in ro.product.manufacturer / ro.product.brand.
    # These are checked first because they're the most reliable signal:
    # a OnePlus on ColorOS reports a CPH model number like an Oppo, and
    # Honor phones mention Huawei in older builds.
    MANUFACTURER_ALIASES = {
        'samsung': 'samsung',
        'xiaomi': 'xiaomi', 'redmi': 'xiaomi', 'poco': 'xiaomi',
        'oppo': 'oppo',
        'vivo': 'vivo', 'iqoo': 'vivo',
        'realme': 'realme',
        'tecno': 'tecno', 'tecno mobile limited': 'tecno',
        'oneplus': 'oneplus',
        'huawei': 'huawei',
        'honor': 'honor', 'hihonor': 'honor',
        'motorola': 'motorola',
        'nothing': 'nothing',
        'asus': 'asus',
        'google': 'google',
        'infinix': 'infinix', 'infinix mobility limited': 'infinix',
        'lenovo': 'lenovo',
    }

    # Fallback when brand/manufacturer are generic (some carrier builds
    # and ROMs report odd values). Anchored to the start of the model
    # string so short prefixes like "op" or "v2" don't match mid-word.
    MODEL_PATTERNS = {
        'samsung': [r'^sm-', r'^galaxy'],
        'xiaomi': [r'^redmi', r'^poco', r'^mi \d'],
        'realme': [r'^rmx\d'],
        'oneplus': [r'^oneplus', r'^nord', r'^(ne|le|kb|in|hd|gm)\d{4}'],
        'oppo': [r'^cph\d'],
        'vivo': [r'^v\d{4}', r'^iqoo'],
        'motorola': [r'^moto', r'^xt\d{4}'],
        'google': [r'^pixel'],
        'nothing': [r'^a0(63|65|142)'],
        'asus': [r'^asus_', r'^zenfone', r'^rog'],
        'tecno': [r'^tecno'],
        'infinix': [r'^infinix'],
        'lenovo': [r'^lenovo', r'^tb-'],
    }

    # brand id -> (module path, class name)
    REMOVERS = {
        'samsung': ('Samsung.samsung_remover', 'SamsungRemover'),
        'xiaomi': ('Xiaomi.xiaomi_remover', 'XiaomiRemover'),
        'oppo': ('Oppo.oppo_remover', 'OppoRemover'),
        'vivo': ('Vivo.vivo_remover', 'VivoRemover'),
        'realme': ('Realme.realme_remover', 'RealmeRemover'),
        'tecno': ('Tecno.tecno_remover', 'TecnoRemover'),
        'oneplus': ('OnePlus.oneplus_remover', 'OnePlusRemover'),
        'huawei': ('Huawei.huawei_remover', 'HuaweiRemover'),
        'honor': ('Honor.honor_remover', 'HonorRemover'),
        'motorola': ('Motorola.motorola_remover', 'MotorolaRemover'),
        'nothing': ('Nothing.nothing_remover', 'NothingRemover'),
        'asus': ('Asus.asus_remover', 'AsusRemover'),
        'google': ('Google.google_remover', 'GoogleRemover'),
        'infinix': ('Infinix.infinix_remover', 'InfinixRemover'),
        'lenovo': ('Lenovo.lenovo_remover', 'LenovoRemover'),
    }

    DISPLAY_NAMES = {'oneplus': 'OnePlus', 'google': 'Google Pixel'}

    @classmethod
    def display_name(cls, brand_id: str) -> str:
        return cls.DISPLAY_NAMES.get(brand_id, brand_id.title())

    @classmethod
    def supported_brands(cls) -> List[str]:
        return [cls.display_name(b) for b in cls.REMOVERS]

    def __init__(self, test_mode: bool = False):
        self.device_info = None
        self.test_mode = test_mode
        self.adb_path: Optional[str] = None
        self.device_serial: Optional[str] = None
        self._last_wifi_endpoint: Optional[str] = None
    
    def get_device_info(self) -> Optional[dict]:
        while True:
            if self.test_mode:
                print("TEST MODE: Using mock device information")
                self.device_info = {
                    'brand': 'test_brand',
                    'model': 'test_model',
                    'manufacturer': 'test_manufacturer',
                    'detected_brand': 'samsung'
                }
                self.device_serial = None
                return self.device_info

            if not self.adb_path:
                try:
                    self.adb_path = resolve_adb_path()
                except ADBNotFoundError as exc:
                    print(str(exc))
                    decision = self._prompt_enable_test_mode()
                    if decision == 'test':
                        continue
                    if decision == 'quit':
                        return None
                    continue

            try:
                devices = list_devices(self.adb_path)
            except ADBCommandError as exc:
                print("Failed to communicate with adb. Ensure the platform tools are installed and your device is connected.")
                if exc.stderr:
                    print(exc.stderr.strip())
                if self._prompt_wifi_connection("Attempt to reconnect over Wi-Fi ADB?"):
                    continue
                decision = self._prompt_enable_test_mode()
                if decision == 'test':
                    continue
                if decision == 'quit':
                    return None
                continue

            if not devices:
                print("No devices detected. Ensure USB debugging is enabled and the device is unlocked.")
                if self._prompt_wifi_connection("Would you like to try Wi-Fi ADB instead?"):
                    continue
                decision = self._prompt_enable_test_mode()
                if decision == 'test':
                    continue
                if decision == 'quit':
                    return None
                continue

            authorized = [device for device in devices if device.state == 'device']
            unauthorized = [device for device in devices if device.state != 'device']

            if unauthorized:
                # Separate offline Wi-Fi devices from other unauthorized devices
                offline_wifi = [d for d in unauthorized if d.state == 'offline' and is_wifi_serial(d.serial)]
                other_unauthorized = [d for d in unauthorized if d not in offline_wifi]
                
                # If we have authorized devices and offline Wi-Fi devices, just skip the offline ones
                if authorized and offline_wifi:
                    print("Note: Some stale Wi-Fi connections detected and will be ignored.")
                    # Don't prompt to switch - we have working devices
                elif offline_wifi and not other_unauthorized:
                    print("Detected Wi-Fi device(s) that need authorization:")
                    for device in offline_wifi:
                        print(f"  - {device.summary()}")
                    print("\nOn your device:")
                    print("   1. Unlock the screen if locked")
                    print("   2. Look for 'Allow USB debugging?' popup and tap 'Allow'")
                    print("   3. If no popup appears, disable and re-enable 'Wireless debugging'")
                    print("\nWait a moment, then type 'retry' to continue.")
                    
                    if self._prompt_wifi_connection("Switch to Wi-Fi debugging?"):
                        continue
                elif unauthorized:
                    print("Detected devices that are not ready:")
                    for device in unauthorized:
                        print(f"  - {device.summary()}")
                    print("Unlock your device and accept the USB debugging prompt, then try again.")
                    
                    if self._prompt_wifi_connection("Switch to Wi-Fi debugging?"):
                        continue
            
            # If we have authorized devices, proceed with selection even if some are unauthorized
            if not authorized:
                if self._prompt_wifi_connection("No authorised devices detected. Try Wi-Fi ADB?"):
                    continue
                decision = self._prompt_enable_test_mode()
                if decision == 'test':
                    continue
                if decision == 'quit':
                    return None
                continue

            selected = self._select_device(authorized)
            if not selected:
                decision = self._prompt_enable_test_mode()
                if decision == 'test':
                    continue
                if decision == 'quit':
                    return None
                continue

            self.device_serial = selected.serial
            if is_wifi_serial(self.device_serial):
                self._last_wifi_endpoint = self.device_serial

            try:
                brand = self._get_prop('ro.product.brand')
                model = self._get_prop('ro.product.model')
                manufacturer = self._get_prop('ro.product.manufacturer')
            except ADBCommandError as exc:
                print("Failed to read device information via adb.")
                if exc.stderr:
                    print(exc.stderr.strip())
                if 'unauthorized' in (exc.stderr or exc.stdout or '').lower():
                    print("Authorize this computer on your device and try again.")
                decision = self._prompt_enable_test_mode()
                if decision == 'test':
                    continue
                if decision == 'quit':
                    return None
                continue

            brand = brand.lower()
            model = model.lower()
            manufacturer = manufacturer.lower()

            detected_brand = self._detect_brand(brand, model, manufacturer)

            self.device_info = {
                'brand': brand,
                'model': model,
                'manufacturer': manufacturer,
                'detected_brand': detected_brand
            }

            return self.device_info
    
    @classmethod
    def _detect_brand(cls, brand: str, model: str, manufacturer: str) -> Optional[str]:
        brand = brand.strip().lower()
        model = model.strip().lower()
        manufacturer = manufacturer.strip().lower()

        for value in (manufacturer, brand):
            if value in cls.MANUFACTURER_ALIASES:
                return cls.MANUFACTURER_ALIASES[value]

        for brand_id, patterns in cls.MODEL_PATTERNS.items():
            if any(re.search(pattern, model) for pattern in patterns):
                return brand_id

        return None

    def get_supported_remover(self):
        if not self.device_info:
            self.get_device_info()
        
        if not self.device_info or not self.device_info['detected_brand']:
            if self.test_mode:
                brand_ids = list(self.REMOVERS)
                print("\nAvailable brands for testing:")
                for i, brand_id in enumerate(brand_ids, 1):
                    print(f"{i}. {self.display_name(brand_id)}")
                choice = input(f"Select brand for testing (1-{len(brand_ids)}): ").strip()

                if not choice.isdigit() or not 1 <= int(choice) <= len(brand_ids):
                    print("Invalid choice")
                    return None
                brand = brand_ids[int(choice) - 1]
            else:
                return None
        else:
            brand = self.device_info['detected_brand']
        
        if brand not in self.REMOVERS:
            print(f"Brand '{brand}' is not yet supported")
            return None

        module_name, class_name = self.REMOVERS[brand]
        try:
            module = importlib.import_module(module_name)
            remover = getattr(module, class_name)(test_mode=self.test_mode)
        except (ImportError, AttributeError) as e:
            print(f"Failed to load remover for {brand}: {e}")
            return None

        remover.configure_adb(self.adb_path, self.device_serial)
        return remover

    def print_device_info(self):
        if not self.device_info:
            self.get_device_info()
        
        if self.device_info:
            mode_text = " (TEST MODE)" if self.test_mode else ""
            print(f"Device Information{mode_text}:")
            print(f"  Brand: {self.device_info['brand']}")
            print(f"  Model: {self.device_info['model']}")
            print(f"  Manufacturer: {self.device_info['manufacturer']}")
            print(f"  Detected Brand: {self.device_info['detected_brand'] or 'Unknown'}")
        else:
            print("No device information available")

    def _prompt_enable_test_mode(self) -> str:
        while True:
            choice = input(
                "Do you want to run in test mode anyway? (y/n or 'quit' to cancel): "
            ).lower().strip()

            if choice in {'y', 'yes'}:
                self.test_mode = True
                print("Continuing in test mode - adb commands will be mocked")
                return 'test'

            if choice in {'n', 'no'}:
                print("Okay, we'll keep trying to detect the device normally.")
                return 'retry'

            if choice in {'quit', 'q', 'exit', 'cancel'}:
                print("Cancelling device detection.")
                return 'quit'

            print("Please respond with 'y', 'n', or type 'quit' to cancel.")

    def _prompt_connection_retry(self) -> str:
        while True:
            response = (
                input("Type 'retry' once the issue is fixed, 'test' to continue in test mode, or 'quit' to cancel: ")
                .strip()
                .lower()
            )

            if response in {'retry', 'r', 'yes', 'y'}:
                return 'retry'
            if response in {'test', 't'}:
                return 'test'
            if response in {'quit', 'q', 'exit', 'cancel'}:
                return 'quit'

            print("Invalid option. Please type 'retry', 'test', or 'quit'.")

    def _select_device(self, devices: List[DeviceState]) -> Optional[DeviceState]:
        if not devices:
            return None

        if len(devices) == 1:
            device = devices[0]
            print(f"Using device: {device.summary()}")
            return device

        print("Multiple authorised devices detected:")
        for index, device in enumerate(devices, start=1):
            print(f"  {index}. {device.summary()}")

        while True:
            selection = input(f"Select device (1-{len(devices)}) or 'c' to cancel: ").strip().lower()
            if selection in {'c', 'cancel', 'q', 'quit'}:
                print("Device selection cancelled")
                return None

            try:
                idx = int(selection)
            except ValueError:
                print("Invalid selection. Please try again.")
                continue

            if 1 <= idx <= len(devices):
                device = devices[idx - 1]
                print(f"Using device: {device.summary()}")
                return device

            print("Selection out of range. Please try again.")

    def _get_prop(self, property_name: str) -> str:
        if not self.adb_path or not self.device_serial:
            raise ADBCommandError("ADB context not initialised")

        result = run_command(
            self.adb_path,
            ['shell', 'getprop', property_name],
            device_serial=self.device_serial,
            timeout=10,
            check=True,
        )
        return result.stdout.strip()

    def enable_tcpip_on_current_device(self, port: int = DEFAULT_TCPIP_PORT) -> bool:
        if not self.adb_path or not self.device_serial:
            return False

        try:
            activate_tcpip_mode(
                self.adb_path,
                device_serial=self.device_serial,
                port=port,
            )
            return True
        except ADBCommandError as exc:
            print("Failed to enable TCP/IP mode on the connected device.")
            if exc.stderr:
                print(exc.stderr.strip())
            return False

    def connect_via_wifi(
        self,
        endpoint: Optional[str] = None,
        *,
        pairing_host: Optional[str] = None,
        pairing_code: Optional[str] = None,
    ) -> bool:
        if endpoint:
            if ':' not in endpoint:
                endpoint = f"{endpoint}:{DEFAULT_TCPIP_PORT}"
            pairing_host = pairing_host or endpoint
            try:
                if pairing_code:
                    pair_device(self.adb_path or resolve_adb_path(), pairing_host, pairing_code)
                device = connect_wifi_device(self.adb_path or resolve_adb_path(), endpoint)
            except (ADBCommandError, DeviceSelectionError) as exc:
                print("Failed to connect over Wi-Fi.")
                if isinstance(exc, ADBCommandError) and exc.stderr:
                    print(exc.stderr.strip())
                if isinstance(exc, DeviceSelectionError) and exc.devices:
                    print("Currently visible devices:")
                    for dev in exc.devices:
                        print(f"  - {dev.summary()}")
                return False

            self.adb_path = self.adb_path or resolve_adb_path()
            self.device_serial = device.serial
            self._last_wifi_endpoint = endpoint
            print(f"Connected to {device.summary()} over Wi-Fi.")
            return True

        return self._connect_via_wifi()

    def _prompt_wifi_connection(self, prompt: str) -> bool:
        while True:
            answer = input(f"{prompt} (y/n/t for test): ").strip().lower()
            if answer in {'y', 'yes'}:
                return self._connect_via_wifi()
            if answer in {'t', 'test'}:
                self.test_mode = True
                print("Switching to test mode - adb commands will be mocked")
                return True
            if answer in {'n', 'no', 'skip', 's'}:
                return False
            print("Please answer with 'y' (yes), 'n' (no), or 't' (test mode).")

    def _cleanup_offline_wifi_devices(self, devices: List[DeviceState]) -> None:
        """Disconnect offline Wi-Fi devices to clean up stale connections."""
        from core.adb_utils import disconnect_device
        
        offline_wifi = [d for d in devices if d.state == 'offline' and is_wifi_serial(d.serial)]
        if offline_wifi and self.adb_path:
            for device in offline_wifi:
                try:
                    disconnect_device(self.adb_path, device.serial)
                except Exception:
                    pass

    def _connect_via_wifi(self) -> bool:
        if not self.adb_path:
            try:
                self.adb_path = resolve_adb_path()
            except ADBNotFoundError as exc:
                print(str(exc))
                return False

        default_host = self._last_wifi_endpoint or ""
        prompt = "Enter the device IP address (append :port if not using 5555): "
        if default_host:
            prompt = f"Enter the device IP address (press Enter for {default_host}): "

        endpoint = input(prompt).strip()
        if not endpoint and default_host:
            endpoint = default_host

        if not endpoint:
            print("No address entered. Skipping Wi-Fi connection.")
            return False

        if ':' not in endpoint:
            endpoint = f"{endpoint}:{DEFAULT_TCPIP_PORT}"

        needs_pairing: Optional[bool] = None
        while needs_pairing is None:
            decision = input("Does the device show a pairing code? (y/n): ").strip().lower()
            if decision in {'y', 'yes'}:
                needs_pairing = True
            elif decision in {'n', 'no'}:
                needs_pairing = False
            else:
                print("Please answer with 'y' or 'n'.")

        if needs_pairing:
            pair_host = input(
                "Enter the pairing IP:port shown on the device (leave blank to reuse the same host): "
            ).strip()
            if not pair_host:
                pair_host = endpoint

            pairing_code = input("Enter the six-digit pairing code: ").strip()
            if not pairing_code:
                print("Pairing code missing. Cannot continue with Wi-Fi pairing.")
                return False

            try:
                pair_device(self.adb_path, pair_host, pairing_code)
                print(f"Paired with {pair_host}.")
            except ADBCommandError as exc:
                print("Failed to pair with the device.")
                if exc.stderr:
                    print(exc.stderr.strip())
                return False

        try:
            device = connect_wifi_device(self.adb_path, endpoint)
        except ADBCommandError as exc:
            print("Failed to connect over Wi-Fi.")
            if exc.stderr:
                print(exc.stderr.strip())
            return False
        except DeviceSelectionError as exc:
            print("Connected but the device did not appear in the adb list.")
            if exc.devices:
                print("Currently visible devices:")
                for device in exc.devices:
                    print(f"  - {device.summary()}")
            return False

        self.device_serial = device.serial
        self._last_wifi_endpoint = endpoint
        
        if device.state == 'offline':
            print(f"Device connected but showing as [offline].")
            print("This usually means:")
            print("  1. The device screen is locked - Please unlock it")
            print("  2. You need to accept the USB debugging authorization popup")
            print("  3. Wait a few seconds for the connection to stabilize")
            print("\nThe device IS connected. Please unlock and authorize, then continue.")
            print("The script will proceed and attempt to use the device.")
        else:
            print(f"Connected to {device.summary()} over Wi-Fi.")
        
        return True
