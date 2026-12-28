import subprocess
import json
import os
import logging
from typing import List, Dict, Optional
from abc import ABC, abstractmethod

from .adb_utils import (
    ADBCommandError,
    ADBNotFoundError,
    DEFAULT_TCPIP_PORT,
    DeviceSelectionError,
    DeviceState,
    connect_wifi_device,
    list_devices,
    pair_device,
    resolve_adb_path,
    run_command,
    is_wifi_serial,
)

from .batch import PACKAGE_RE, risk_lookup
from .removal_history import RemovalHistory

try:
    from .package_registry import PackageRegistry
    REGISTRY_AVAILABLE = True
except ImportError:
    REGISTRY_AVAILABLE = False


# Packages that should never be offered for removal in the "list all apps" view.
CORE_SYSTEM_PACKAGES = frozenset({
    'android',
    'com.android.systemui',
    'com.android.settings',
    'com.android.launcher',
    'com.android.launcher3',
    'com.android.phone',
    'com.android.contacts',
})


def parse_selection(text: str, count: int) -> List[int]:
    """Turn input like "1,3,5-8" or "all" into sorted, de-duplicated 1-based indices.

    Raises ValueError for malformed input. Numbers outside 1..count are dropped.
    """
    text = text.strip().lower()
    if text == 'all':
        return list(range(1, count + 1))

    indices = set()
    for chunk in text.split(','):
        chunk = chunk.strip()
        if not chunk:
            continue
        if '-' in chunk:
            start, end = (int(part) for part in chunk.split('-', 1))
            if start > end:
                start, end = end, start
            indices.update(range(max(1, start), min(count, end) + 1))
        else:
            indices.add(int(chunk))
    return sorted(i for i in indices if 1 <= i <= count)


class BloatwareRemover(ABC):
    def __init__(self, brand: str, config_file: str = None, test_mode: bool = False, use_registry: bool = True):
        self.brand = brand
        self.config_file = config_file or f"{brand.lower()}_config.json"
        self.test_mode = test_mode
        # Turn packages off with `pm disable-user` instead of uninstalling them.
        self.disable_only = False
        self.use_registry = use_registry and REGISTRY_AVAILABLE
        self.logger = self._setup_logging()
        self.packages = self._load_packages()
        self._app_name_cache = {}
        self.adb_path = None
        self.device_serial = None
        self._last_wifi_endpoint = None
        self.history = RemovalHistory()
        self._restore_support = {}

    def _setup_logging(self) -> logging.Logger:
        # basicConfig() only configures the root logger once, so with several
        # removers in one process every brand ended up writing to the first
        # brand's log file. Give each brand its own logger instead.
        logger = logging.getLogger(f'{self.brand}Remover')
        if not logger.handlers:
            logger.setLevel(logging.INFO)
            logger.propagate = False
            formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
            # The menus already print progress, so the console only gets
            # warnings and errors; the log file keeps everything.
            console = logging.StreamHandler()
            console.setLevel(logging.WARNING)
            for handler in (
                logging.FileHandler(f'{self.brand.lower()}_removal.log', delay=True),
                console,
            ):
                handler.setFormatter(formatter)
                logger.addHandler(handler)
        return logger
    
    def _load_packages(self) -> Dict:
        if self.use_registry and REGISTRY_AVAILABLE:
            try:
                registry = PackageRegistry()
                brand_data = registry.get_packages_for_brand(self.brand.lower())
                if brand_data:
                    self.logger.info(f"Loaded packages from centralized registry for {self.brand}")
                    risks = risk_lookup(registry.registry_data)
                    return {'categories': {
                        category: [dict(pkg, risk=risks[pkg['name']]) for pkg in packages]
                        for category, packages in brand_data.items()
                    }}
            except Exception as e:
                self.logger.warning(f"Failed to load from registry: {e}, falling back to legacy config")
        
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    return json.load(f)
            else:
                return self._get_default_packages()
        except Exception as e:
            self.logger.error(f"Failed to load config: {e}")
            return self._get_default_packages()
    
    def _convert_registry_format(self, brand_data: Dict) -> Dict:
        categories = {}
        for category_id, category_data in brand_data.get('categories', {}).items():
            package_list = []
            for package in category_data.get('packages', []):
                package_list.append({
                    'name': package['name'],
                    'description': package['description'],
                    'risk': package['risk']
                })
            categories[category_id] = package_list
        return {'categories': categories}
    
    @abstractmethod
    def _get_default_packages(self) -> Dict:
        pass
    
    def check_device_connection(self) -> bool:
        while True:
            if self.test_mode:
                print("Running in test mode - skipping device connection check")
                return True

            try:
                adb_path = self._ensure_adb_path()
            except ADBNotFoundError as exc:
                print(str(exc))
                decision = self._prompt_enable_test_mode()
                if decision == 'test':
                    return True
                if decision == 'quit':
                    return False
                continue

            try:
                devices = list_devices(adb_path)
            except ADBCommandError as exc:
                self.logger.error("Failed to query devices: %s", exc)
                if self.device_serial:
                    return False
                print("\nADB could not communicate with the device.")
                print("Please make sure Developer options and USB debugging are enabled, then reconnect the cable.")
                print("   Enable Developer options: Settings > About phone > tap 'Build number' seven times.")
                print("   Enable USB debugging: Settings > System > Developer options > toggle USB debugging on.")
                print("   Reconnect the device and accept the USB debugging prompt if shown.")
                if self._prompt_wifi_connection("Attempt to connect over Wi-Fi ADB instead?"):
                    continue
                action = self._prompt_connection_retry()
                if action == "retry":
                    continue
                if action == "test":
                    decision = self._prompt_enable_test_mode()
                    if decision == 'test':
                        return True
                    if decision == 'quit':
                        return False
                    continue
                return False

            if self.device_serial:
                if any(d.serial == self.device_serial and d.state == 'device' for d in devices):
                    return True
                print("Selected device disconnected. Reconnect it and try again.")
                return False

            if not devices:
                print("\nNo devices detected.")
                print("Connect your phone and enable USB debugging:")
                print("  1. Unlock the device and connect it via USB.")
                print("  2. If Developer options aren't visible, enable them by tapping 'Build number' seven times.")
                print("  3. Open Developer options and enable USB debugging.")
                print("  4. Confirm the 'Allow USB debugging' prompt on the device.")
                if self._prompt_wifi_connection("Would you like to try Wi-Fi debugging instead?"):
                    continue
                action = self._prompt_connection_retry()
                if action == "retry":
                    continue
                if action == "test":
                    decision = self._prompt_enable_test_mode()
                    if decision == 'test':
                        return True
                    if decision == 'quit':
                        return False
                    continue
                return False

            authorized = [device for device in devices if device.state == 'device']
            pending = [device for device in devices if device.state != 'device']

            if pending:
                offline_wifi = [d for d in pending if d.state == 'offline' and is_wifi_serial(d.serial)]
                other_pending = [d for d in pending if d not in offline_wifi]
                
                if authorized and offline_wifi and not other_pending:
                    print("\nNote: Ignoring stale offline Wi-Fi connections.")
                elif offline_wifi and not other_pending:
                    print("\nDetected Wi-Fi device(s) that need authorization:")
                    for device in offline_wifi:
                        print(f"  - {device.summary()}")
                    print("\nOn your device:")
                    print("   1. Unlock the screen if locked")
                    print("   2. Look for 'Allow USB debugging?' popup and tap 'Allow'")
                    print("   3. If no popup appears, disable and re-enable 'Wireless debugging'")
                    print("\nWait a moment, then type 'retry' to continue.")
                    
                    if self._prompt_wifi_connection("Switch to Wi-Fi debugging?"):
                        continue
                    action = self._prompt_connection_retry()
                    if action == "retry":
                        continue
                    if action == "test":
                        decision = self._prompt_enable_test_mode()
                        if decision == 'test':
                            return True
                        if decision == 'quit':
                            return False
                        continue
                    return False
                else:
                    print("\nDetected devices that still need attention:")
                    for device in pending:
                        self._show_device_state_instructions(device)
                    
                    if self._prompt_wifi_connection("Switch to Wi-Fi debugging?"):
                        continue
                    action = self._prompt_connection_retry()
                    if action == "retry":
                        continue
                    if action == "test":
                        decision = self._prompt_enable_test_mode()
                        if decision == 'test':
                            return True
                        if decision == 'quit':
                            return False
                        continue
                    return False

            if not authorized:
                print("No authorised devices were detected after reconnection attempts.")
                if self._prompt_wifi_connection("Try connecting via Wi-Fi ADB?"):
                    continue
                decision = self._prompt_enable_test_mode()
                if decision == 'test':
                    return True
                if decision == 'quit':
                    return False
                continue

            selected_device = self._select_device(authorized)
            if selected_device:
                self.device_serial = selected_device.serial
                return True

            print("Device selection cancelled. You can resolve the issue and try again.")
            action = self._prompt_connection_retry()
            if action == "retry":
                continue
            if action == "test":
                decision = self._prompt_enable_test_mode()
                if decision == 'test':
                    return True
                if decision == 'quit':
                    return False
                continue
            return False
    
    def get_installed_packages(self) -> List[str]:
        if self.test_mode:
            return self._get_all_packages()

        if not self.device_serial and not self.check_device_connection():
            return []

        try:
            command = ['shell', 'pm', 'list', 'packages']
            if self.disable_only:
                # Leave apps disabled before this run out of the restore history.
                command.append('-e')
            result = self._run_adb(command + ['--user', '0'], timeout=60)
        except (ADBCommandError, DeviceSelectionError) as exc:
            self.logger.error("Failed to get installed packages: %s", exc)
            print("Unable to retrieve the package list. Ensure the device stays unlocked and USB debugging remains enabled.")
            return []

        packages = [
            line.replace('package:', '').strip()
            for line in result.stdout.split('\n')
            if line.startswith('package:')
        ]
        return packages
    
    def get_disabled_packages(self) -> Optional[List[str]]:
        """Packages that are installed but turned off (pm disable-user)."""
        if self.test_mode:
            return []
        try:
            result = self._run_adb(['shell', 'pm', 'list', 'packages', '-d', '--user', '0'], check=True, timeout=60)
        except (ADBCommandError, DeviceSelectionError) as exc:
            self.logger.warning("Could not list disabled packages: %s", exc)
            return None
        return [line.replace('package:', '').strip() for line in (result.stdout or '').split('\n')
                if line.startswith('package:')]

    def _can_restore_uninstall(self) -> bool:
        # Older Android releases can uninstall for user 0 but have no way to undo it.
        if self.device_serial not in self._restore_support:
            for command in (['cmd', 'package'], ['pm']):
                result = self._run_adb(['shell', *command, 'help'], check=False)
                help_text = f"{result.stdout or ''} {result.stderr or ''}"
                if 'install-existing' in help_text.split():
                    self._restore_support[self.device_serial] = True
                    break
            else:
                # Android 9 implements install-existing but omits it from help.
                # Without a package argument it only validates the command.
                result = self._run_adb(['shell', 'cmd', 'package', 'install-existing'], check=False)
                message = f"{result.stdout or ''} {result.stderr or ''}".strip().lower()
                supported = message == "error: package name not specified"
                self._restore_support[self.device_serial] = supported
                if not supported:
                    print("Could not verify install-existing support. Use --disable to keep apps restorable.")
        return self._restore_support[self.device_serial]

    def uninstall_package(self, package: str) -> bool:
        if package in CORE_SYSTEM_PACKAGES:
            self.logger.warning("Skipping protected system package %s", package)
            return False
        verb = self.action
        if self.test_mode:
            print(f"TEST MODE: Would {verb} package: {package}")
            self.logger.info(f"TEST MODE: Would {verb} package: {package}")
            return True

        if not self.device_serial and not self.check_device_connection():
            return False

        if self.disable_only:
            command = ['shell', 'pm', 'disable-user', '--user', '0', package]
        else:
            command = ['shell', 'pm', 'uninstall', '--user', '0', package]
        try:
            if not self.disable_only and not self._can_restore_uninstall():
                return False
            result = self._run_adb(command, check=False, timeout=60)
        except (ADBCommandError, DeviceSelectionError) as exc:
            self.logger.error("Error removing %s: %s", package, exc)
            return False

        stdout = (result.stdout or "").strip().lower()
        stderr = (result.stderr or "").strip()

        if self.disable_only:
            # Prints "Package <name> new state: disabled-user"
            ok = result.returncode == 0 and 'disabled-user' in stdout
        else:
            ok = result.returncode == 0 and 'success' in stdout.splitlines()
        if ok:
            self.logger.info("Successfully %sd: %s", verb, package)
            try:
                self.history.record(package, self.brand, self.device_serial,
                                    method='disable' if self.disable_only else 'uninstall')
            except OSError as exc:
                self.logger.warning("Could not update removal history: %s", exc)
            return True

        self.logger.warning("Failed to %s %s - %s", verb, package, stderr or stdout or "Unknown error")
        return False
    
    def backup_packages(self, packages: List[str]) -> bool:
        import datetime
        stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
        backup_file = f"{self.brand.lower()}_backup_{stamp}.json"
        try:
            backup_data = {
                'brand': self.brand,
                'packages': packages,
                'timestamp': datetime.datetime.now().isoformat(),
                'test_mode': self.test_mode
            }
            
            with open(backup_file, 'w') as f:
                json.dump(backup_data, f, indent=2)
            
            mode_text = "TEST MODE: " if self.test_mode else ""
            print(f"{mode_text}Backup created: {backup_file}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to create backup: {e}")
            return False
    
    def get_app_name(self, package_name: str) -> str:
        if package_name in self._app_name_cache:
            return self._app_name_cache[package_name]

        if self.test_mode:
            app_names = {
                'com.android.chrome': 'Chrome',
                'com.google.android.gm': 'Gmail',
                'com.facebook.katana': 'Facebook',
                'com.instagram.android': 'Instagram'
            }
            # no device to ask, so use the registry's description as the label
            descriptions = {
                info['name']: info.get('description', '')
                for package_list in self.packages.get('categories', {}).values()
                for info in package_list
            }
            app_label = (app_names.get(package_name)
                         or descriptions.get(package_name)
                         or f"Test App ({package_name.split('.')[-1]})")
            self._app_name_cache[package_name] = app_label
            return app_label
        
        try:
            result = self._run_adb(['shell', 'pm', 'dump', package_name], timeout=10, check=False)

            for line in result.stdout.split('\n'):
                if 'applicationLabel=' in line:
                    label = line.split('applicationLabel=')[1].strip()
                    if label:
                        self._app_name_cache[package_name] = label
                        return label

            if 'labelRes=' in result.stdout and 'labelRes=0x0' not in result.stdout:
                alt = self._run_adb(['shell', 'dumpsys', 'package', package_name], timeout=10, check=False)
                for line in alt.stdout.split('\n'):
                    if 'applicationLabel=' in line:
                        label = line.split('applicationLabel=')[1].strip()
                        if label:
                            self._app_name_cache[package_name] = label
                            return label

            lookup = self._run_adb(['shell', 'pm', 'list', 'packages', '-f', package_name], timeout=10, check=False)
            if lookup.stdout.strip():
                fallback = package_name.split('.')[-1].title()
                self._app_name_cache[package_name] = fallback
                return fallback

        except (ADBCommandError, DeviceSelectionError):
            pass

        fallback = package_name.split('.')[-1].title()
        self._app_name_cache[package_name] = fallback
        return fallback

    def get_package_metadata(self, package_name: str) -> Dict[str, str]:
        categories = self.packages.get('categories', {})
        for category, package_list in categories.items():
            for package_info in package_list:
                if package_info['name'] == package_name:
                    return {
                        'risk': package_info.get('risk', 'safe'),
                        'description': package_info.get('description', 'No description'),
                        'category': category
                    }
        return {
            'risk': 'unknown',
            'description': 'Not listed in curated bloatware configuration',
            'category': 'unknown'
        }

    def list_all_apps_removal(self) -> None:
        if not self.check_device_connection():
            return

        print("Fetching all installed applications...")
        installed_packages = self.get_installed_packages()

        if not installed_packages:
            print("No packages found or failed to retrieve package list")
            return

        mode_text = " (TEST MODE)" if self.test_mode else ""
        print(f"\n{self.brand} - All Apps Removal Tool{mode_text}")
        print("=" * 50)

        if self.test_mode:
            print("Running in test mode - no actual changes will be made")
            print("=" * 50)

        print("Loading app information...")
        app_info: List[Dict[str, str]] = []

        for index, package in enumerate(installed_packages):
            # Exact match only: a substring check on 'android' used to hide
            # nearly every app (com.google.android.youtube and so on).
            if package in CORE_SYSTEM_PACKAGES:
                continue

            if index % 50 == 0:
                print(f"Processed {index}/{len(installed_packages)} packages...")

            app_name = self.get_app_name(package)
            metadata = self.get_package_metadata(package)

            app_info.append(
                {
                    'package': package,
                    'name': app_name,
                    'risk': metadata['risk'],
                    'description': metadata['description'],
                }
            )

        app_info.sort(key=lambda entry: entry['name'].lower())

        print(f"\nFound {len(app_info)} applications")
        print("=" * 50)

        risk_labels = {
            'safe': '[SAFE]',
            'caution': '[CAUTION]',
            'dangerous': '[DANGER]',
            'unknown': '[UNKNOWN]',
        }

        print("All installed applications:")
        print("-" * 50)

        for position, app in enumerate(app_info, 1):
            risk_indicator = risk_labels.get(app['risk'], '[UNKNOWN]')
            print(f"{position:3d}. {risk_indicator} {app['name']}")
            print(f"     Package: {app['package']}")
            print(f"     Description: {app['description']}")
            print()

        print("=" * 50)
        print(f"Now select which apps to {self.action}:")
        print("Enter app numbers separated by commas (e.g., 1,3,5-8,12)")
        print("Or enter 'all' to select all apps")
        print("Or enter 'none' to cancel")
        print("-" * 50)

        while True:
            selection = input("Enter your selection: ").strip().lower()

            if selection == 'none':
                print("No apps selected for removal")
                return

            try:
                indices = parse_selection(selection, len(app_info))
            except ValueError:
                print("Invalid format. Please use numbers, ranges (1-5), or commas (1,3,5)")
                print("Example: 1,3,5-8,12")
                continue

            if not indices:
                print(f"No valid numbers between 1 and {len(app_info)}. Please try again.")
                continue
            break

        selected_packages = []
        selected_apps = []

        for index in indices:
            app = app_info[index - 1]
            selected_packages.append(app['package'])
            selected_apps.append(app)

        print(f"\nSelected {len(selected_packages)} apps to {self.action}:")
        print("-" * 50)

        for position, app in enumerate(selected_apps, 1):
            risk_indicator = risk_labels.get(app['risk'], '[UNKNOWN]')
            print(f"{position:3d}. {risk_indicator} {app['name']}")
            print(f"     Package: {app['package']}")
            print(f"     Description: {app['description']}")
            print()

        print("=" * 50)
        if input("Create a backup first? (y/n): ").lower().strip() == 'y':
            self.backup_packages(selected_packages)

        confirm_text = "yes" if not self.test_mode else "y"
        message = (
            f"TEST MODE: Would {self.action} the selected apps"
            if self.test_mode
            else f"This will {self.action} the selected apps from the current user"
        )
        print(f"\n{message}")

        if input(f"Proceed and {self.action} the selected apps? (type '{confirm_text}' to confirm): ").lower().strip() == confirm_text:
            self.remove_packages(selected_packages)
        else:
            print("Removal cancelled")

    def interactive_removal(self) -> None:
        if not self.check_device_connection():
            return
        
        installed_packages = self.get_installed_packages()
        
        mode_text = " (TEST MODE)" if self.test_mode else ""
        print(f"\n{self.brand} Bloatware Removal Tool{mode_text}")
        print("-" * 40)
        
        if self.test_mode:
            print("Running in test mode - no actual changes will be made")
            print("-" * 40)
        
        categories = self.packages.get('categories', {})
        installed = set(installed_packages)
        candidates = [
            (category, info)
            for category, package_list in categories.items()
            for info in package_list
            if info['name'] in installed and info['name'] not in CORE_SYSTEM_PACKAGES
        ]
        selected_packages = []

        if not candidates:
            print("None of the listed packages are installed on this phone.")
            return

        print(f"{len(candidates)} listed packages are installed. Answer y/n for each, or q to stop and review.")
        risk_indicator = {'safe': '[SAFE]', 'caution': '[CAUTION]', 'dangerous': '[DANGER]'}
        current_category = None

        for position, (category, package_info) in enumerate(candidates, 1):
            if category != current_category:
                current_category = category
                print(f"\n{category.upper()} PACKAGES:")

            package_name = package_info['name']
            risk_level = package_info.get('risk', 'safe')
            print(f"  ({position}/{len(candidates)}) {risk_indicator.get(risk_level, '[UNKNOWN]')} {package_name}")
            print(f"    {package_info.get('description', 'No description')}")

            choice = input(f"    {self.action.capitalize()} this package? (y/n/q): ").lower().strip()
            if choice == 'q':
                break
            if choice == 'y':
                selected_packages.append(package_name)

        if selected_packages:
            print(f"\nSelected {len(selected_packages)} packages to {self.action}")
            
            if input("Create a backup first? (y/n): ").lower().strip() == 'y':
                self.backup_packages(selected_packages)
            
            if input(f"Proceed and {self.action} the selected apps? (y/n): ").lower().strip() == 'y':
                self.remove_packages(selected_packages)
        else:
            print("No packages selected")
    
    @property
    def action(self) -> str:
        return "disable" if self.disable_only else "remove"

    def remove_packages(self, packages: List[str] = None, skip_connection_check: bool = False) -> None:
        if not skip_connection_check and not self.check_device_connection():
            return
        
        if packages is None:
            packages = self._get_all_packages()
        
        mode_text = "TEST MODE: " if self.test_mode else ""
        print(f"{mode_text}Preparing to {self.action} {len(packages)} packages...")
        
        success_count = 0
        failed_count = 0
        
        for package in packages:
            if self.uninstall_package(package):
                success_count += 1
            else:
                failed_count += 1
        
        print(f"\n{mode_text}Done:")
        print(f"  Successfully {self.action}d: {success_count}")
        print(f"  Failed to {self.action}: {failed_count}")
        
        if failed_count > 0 and not self.test_mode:
            print("Check the log file for details on failed removals")
        elif self.test_mode:
            print("No actual changes were made - this was a test run")
    
    def bulk_removal_candidates(self, installed: List[str], include_caution: bool) -> Dict[str, List[str]]:
        """Split the listed packages that are installed by risk.

        Returns {'remove': [...], 'skipped_dangerous': [...], 'skipped_caution': [...]}.
        Dangerous packages are never removed in bulk.
        """
        installed_set = set(installed)
        result = {'remove': [], 'skipped_caution': [], 'skipped_dangerous': []}
        seen = set()
        for package_list in self.packages.get('categories', {}).values():
            for info in package_list:
                name = info['name']
                if name in seen or name not in installed_set or name in CORE_SYSTEM_PACKAGES:
                    continue
                seen.add(name)
                risk = info.get('risk', 'caution')
                if risk == 'safe' or (risk == 'caution' and include_caution):
                    result['remove'].append(name)
                elif risk == 'caution':
                    result['skipped_caution'].append(name)
                else:
                    result['skipped_dangerous'].append(name)
        return result

    def remove_all_listed(self) -> None:
        """Remove every installed SAFE package on the brand list, and CAUTION ones if asked."""
        if not self.check_device_connection():
            return
        installed = self.get_installed_packages()
        if not installed:
            print("Could not read the installed packages.")
            return

        safe_only = self.bulk_removal_candidates(installed, include_caution=False)
        n_safe = len(safe_only['remove'])
        n_caution = len(safe_only['skipped_caution'])
        n_dangerous = len(safe_only['skipped_dangerous'])
        print(f"Installed from the {self.brand} list: {n_safe} safe, {n_caution} caution, {n_dangerous} dangerous.")
        if n_dangerous:
            print("Dangerous packages are never removed in bulk. Pick them one by one in option 1 or 2 if you need to.")

        include_caution = False
        if n_caution:
            include_caution = input(f"Also {self.action} the CAUTION packages? (y/N): ").lower().strip() == 'y'
        packages = self.bulk_removal_candidates(installed, include_caution)['remove']
        if not packages:
            print(f"Nothing to {self.action}.")
            return

        mode_text = "TEST MODE: " if self.test_mode else ""
        print(f"{mode_text}{len(packages)} packages will be {self.action}d.")
        if input("Create a backup first? (y/n): ").lower().strip() == 'y':
            self.backup_packages(packages)
        if input(f"Type 'yes' to {self.action} them: ").lower().strip() != 'yes':
            print("Operation cancelled.")
            return
        self.remove_packages(packages, skip_connection_check=True)

    def _get_all_packages(self) -> List[str]:
        all_packages = []
        categories = self.packages.get('categories', {})
        
        for package_list in categories.values():
            for package_info in package_list:
                all_packages.append(package_info['name'])
        
        return all_packages

    def configure_adb(self, adb_path: Optional[str], device_serial: Optional[str]) -> None:
        if adb_path:
            self.adb_path = adb_path
        if device_serial:
            self.device_serial = device_serial
            if is_wifi_serial(device_serial):
                self._last_wifi_endpoint = device_serial

    def _ensure_adb_path(self) -> str:
        if self.adb_path:
            return self.adb_path

        self.adb_path = resolve_adb_path()
        return self.adb_path

    def _prompt_enable_test_mode(self) -> str:
        while True:
            choice = input(
                "Do you want to run in test mode anyway? (y/n or 'quit' to cancel): "
            ).lower().strip()

            if choice in {'y', 'yes'}:
                print("Continuing in test mode - no actual changes will be made")
                self.test_mode = True
                return 'test'

            if choice in {'n', 'no'}:
                print("Okay, we'll keep trying with the connected device.")
                return 'retry'

            if choice in {'quit', 'q', 'exit', 'cancel'}:
                print("Cancelling device operations.")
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

    def _prompt_wifi_connection(self, message: str) -> bool:
        while True:
            reply = input(f"{message} (y/n/t for test): ").strip().lower()
            if reply in {'y', 'yes'}:
                return self._connect_via_wifi()
            if reply in {'t', 'test'}:
                self.test_mode = True
                print("Switching to test mode - adb commands will be mocked")
                return True
            if reply in {'n', 'no', 'skip', 's'}:
                return False
            print("Please answer with 'y' (yes), 'n' (no), or 't' (test mode).")

    def _connect_via_wifi(self) -> bool:
        try:
            adb_path = self._ensure_adb_path()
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
            print("No address provided. Skipping Wi-Fi connection.")
            return False

        if ':' not in endpoint:
            endpoint = f"{endpoint}:{DEFAULT_TCPIP_PORT}"

        needs_pairing = None
        while needs_pairing is None:
            decision = input("Does the device display a pairing code? (y/n): ").strip().lower()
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
                pair_device(adb_path, pair_host, pairing_code)
                print(f"Paired with {pair_host}.")
            except ADBCommandError as exc:
                print("Failed to pair with the device.")
                if exc.stderr:
                    print(exc.stderr.strip())
                return False

        try:
            device = connect_wifi_device(adb_path, endpoint)
        except ADBCommandError as exc:
            print("Failed to connect over Wi-Fi.")
            if exc.stderr:
                print(exc.stderr.strip())
            return False
        except DeviceSelectionError as exc:
            print(str(exc))
            if exc.devices:
                print("Currently visible devices:")
                for device_state in exc.devices:
                    print(f"  - {device_state.summary()}")
            return False

        self.adb_path = adb_path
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

    def _show_device_state_instructions(self, device: DeviceState) -> None:
        print(f"  - {device.summary()}")
        state = device.state.lower().strip()

        if state == 'unauthorized':
            print("     Unlock the device and ensure USB debugging is enabled in Developer options.")
            print("     When prompted, tap 'Allow' to trust this computer for USB debugging.")
        elif state == 'offline':
            print("     Reconnect the USB cable and toggle USB debugging off and on again.")
            print("     Ensure the device screen stays awake and unlocked.")
        elif state == 'recovery':
            print("     The device is in recovery mode. Boot into Android before running the remover.")
        else:
            print("     Check the USB connection and confirm the device is unlocked with USB debugging enabled.")

    def _select_device(self, authorized_devices: List[DeviceState]) -> Optional[DeviceState]:
        if not authorized_devices:
            return None

        if len(authorized_devices) == 1:
            device = authorized_devices[0]
            print(f"Using device: {device.summary()}")
            return device

        print("Multiple authorised devices detected:")
        for idx, device in enumerate(authorized_devices, start=1):
            print(f"  {idx}. {device.summary()}")

        while True:
            selection = input(f"Select device (1-{len(authorized_devices)}) or 'c' to cancel: ").strip().lower()
            if selection in {'c', 'cancel', 'q', 'quit'}:
                print("Device selection cancelled")
                return None

            try:
                index = int(selection)
            except ValueError:
                print("Invalid selection. Please try again.")
                continue

            if 1 <= index <= len(authorized_devices):
                device = authorized_devices[index - 1]
                print(f"Using device: {device.summary()}")
                return device

            print("Selection out of range. Please try again.")

    def _run_adb(self, args: List[str], *, timeout: int = 15, check: bool = True) -> subprocess.CompletedProcess:
        if self.test_mode:
            raise ADBCommandError("Attempted to execute adb command while in test mode")

        adb_path = self._ensure_adb_path()

        if not self.device_serial:
            raise DeviceSelectionError(
                "No authorised device selected for adb operations", devices=[]
            )

        return run_command(
            adb_path,
            args,
            device_serial=self.device_serial,
            timeout=timeout,
            check=check
        )

    def _forget_restored(self, package: str) -> None:
        try:
            self.history.forget(package, self.device_serial)
        except OSError as exc:
            self.logger.warning("Restored %s but could not update removal history: %s", package, exc)

    def restore_package(self, package: str) -> bool:
        """Reinstall a package that was removed for the current user."""
        if self.test_mode:
            print(f"TEST MODE: Would restore package: {package}")
            return True

        if not self.device_serial and not self.check_device_connection():
            return False

        if self.history.method_for(package, self.device_serial) == 'disable':
            try:
                result = self._run_adb(['shell', 'pm', 'enable', '--user', '0', package], check=False, timeout=60)
            except (ADBCommandError, DeviceSelectionError) as exc:
                self.logger.error("Error enabling %s: %s", package, exc)
                return False
            output = f"{result.stdout or ''} {result.stderr or ''}".strip()
            if result.returncode == 0 and 'new state: enabled' in output.lower():
                self.logger.info("Enabled again: %s", package)
                self._forget_restored(package)
                return True
            self.logger.warning("Failed to enable %s - %s", package, output or "Unknown error")
            return False

        for command in (['shell', 'cmd', 'package', 'install-existing', '--user', '0', package],
                        ['shell', 'pm', 'install-existing', '--user', '0', package]):
            try:
                result = self._run_adb(command, check=False, timeout=60)
            except (ADBCommandError, DeviceSelectionError) as exc:
                self.logger.error("Error restoring %s: %s", package, exc)
                return False

            output = f"{result.stdout or ''} {result.stderr or ''}".strip()
            if result.returncode == 0 and 'installed for user' in output.lower():
                self.logger.info("Restored: %s", package)
                self._forget_restored(package)
                return True
            # Older Android versions don't have `cmd package`; try pm instead.
            if 'unknown command' not in output.lower() and "can't find service" not in output.lower():
                break

        self.logger.warning("Failed to restore %s - %s", package, output or "Unknown error")
        return False

    def restore_removed_packages(self) -> None:
        if not self.check_device_connection():
            return

        print("\nRestore removed apps")
        print("=" * 50)
        if self.test_mode:
            print("Running in test mode - no actual changes will be made")
            print("-" * 50)

        entries = self.history.for_device(self.device_serial)
        if entries:
            print("Apps removed or disabled with this tool:")
            for position, entry in enumerate(entries, 1):
                when = entry.get('removed_at', '').replace('T', ' ')
                action = "disabled" if entry.get("method") == "disable" else "removed"
                print(f"{position:3d}. {entry['package']}  ({action} {when})")
            print()
            print("Enter numbers (1,3,5-8), 'all', a package name, or 'back'.")
        else:
            print("No removals recorded yet. You can still restore an app by its package name.")
            print("Enter a package name, or 'back'.")

        while True:
            choice = input("Restore: ").strip()
            if not choice or choice.lower() in {'back', 'exit', 'quit', 'q'}:
                return

            if '.' in choice or not entries:
                if not PACKAGE_RE.fullmatch(choice):
                    print("Enter a package name such as com.example.app.")
                    continue
                packages = [choice]
            else:
                try:
                    indices = parse_selection(choice, len(entries))
                except ValueError:
                    print("Invalid format. Use numbers (1,2,5), ranges (2-4), 'all' or a package name.")
                    continue
                if not indices:
                    print(f"No valid numbers between 1 and {len(entries)}.")
                    continue
                packages = [entries[i - 1]['package'] for i in indices]

            restored = [p for p in packages if self.restore_package(p)]
            failed = [p for p in packages if p not in restored]
            mode_text = "TEST MODE: " if self.test_mode else ""
            print(f"{mode_text}Restored {len(restored)} of {len(packages)} package(s).")
            for package in failed:
                print(f"  Could not restore {package}. It may not be on this phone's system image.")
            return

    def manual_package_removal(self) -> None:
        if not self.check_device_connection():
            return

        installed_packages = self.get_installed_packages()

        if not installed_packages:
            print("No packages found or failed to retrieve package list")
            return

        print("\nManual Package Removal")
        print("=" * 50)
        if self.test_mode:
            print("Running in test mode - no actual changes will be made")
            print("-" * 50)

        print("Type the full package name (e.g., com.android.chrome) or part of the app name.")
        print("Type 'back' to return to the previous menu.")

        risk_colors = {
            'safe': '[SAFE]',
            'caution': '[CAUTION]',
            'dangerous': '[DANGER]',
            'unknown': '[UNKNOWN]'
        }

        while True:
            query = input("\nEnter package or app name: ").strip()

            if not query:
                print("Please enter a value or type 'back' to exit.")
                continue

            if query.lower() in {'back', 'exit', 'quit', 'q'}:
                print("Returning to main menu.")
                return

            matches = []
            seen = set()
            lowered_query = query.lower()

            for package in installed_packages:
                if package in CORE_SYSTEM_PACKAGES:
                    continue
                app_label = self.get_app_name(package)
                if lowered_query in package.lower() or lowered_query in app_label.lower():
                    if package in seen:
                        continue
                    seen.add(package)
                    metadata = self.get_package_metadata(package)
                    matches.append({
                        'package': package,
                        'name': app_label,
                        'risk': metadata['risk'],
                        'description': metadata['description']
                    })

            if not matches:
                print(f"No packages found matching '{query}'. Try again.")
                continue

            matches.sort(key=lambda x: x['name'].lower())

            print("\nMatches found:")
            print("-" * 50)
            for idx, app in enumerate(matches, 1):
                risk_indicator = risk_colors.get(app['risk'], '[UNKNOWN]')
                print(f"{idx:3d}. {risk_indicator} {app['name']}")
                print(f"     Package: {app['package']}")
                print(f"     Description: {app['description']}")
                print()

            if len(matches) == 1:
                selected_packages = [matches[0]['package']]
            else:
                print(f"Select apps to {self.action} by entering numbers, ranges (1-3), or 'all'.")
                print("Type 'back' to search again without removing anything.")

                while True:
                    selection = input("Selection: ").strip().lower()

                    if not selection:
                        print("Please enter a selection or 'back'.")
                        continue

                    if selection in {'back', 'cancel', 'q'}:
                        selected_packages = []
                        break

                    try:
                        valid_indices = parse_selection(selection, len(matches))
                    except ValueError:
                        print("Invalid format. Use numbers (1,2,5) or ranges (2-4).")
                        continue

                    if valid_indices:
                        selected_packages = [matches[idx - 1]['package'] for idx in valid_indices]
                        break
                    print(f"No valid numbers between 1 and {len(matches)}. Try again.")

            if not selected_packages:
                print("No packages selected.")
                continue

            print("=" * 50)
            if input("Create a backup first? (y/n): ").lower().strip() == 'y':
                self.backup_packages(selected_packages)

            confirm_text = "yes" if not self.test_mode else "y"
            warning_text = (
                f"TEST MODE: Would {self.action} the selected apps"
                if self.test_mode else
                f"This will {self.action} the selected apps from the current user"
            )
            print(f"\n{warning_text}")
            if input(f"Proceed and {self.action} the selected apps? (type '{confirm_text}' to confirm): ").lower().strip() == confirm_text:
                self.remove_packages(selected_packages, skip_connection_check=True)

                if input(f"{self.action.capitalize()} another app? (y/n): ").lower().strip() == 'y':
                    installed_packages = [pkg for pkg in installed_packages if pkg not in selected_packages]
                    for pkg in selected_packages:
                        self._app_name_cache.pop(pkg, None)
                    if not self.test_mode:
                        installed_packages = self.get_installed_packages()
                        if not installed_packages:
                            print("No additional packages detected on the device.")
                            return
                    continue
                else:
                    print("Done.")
                    return
            else:
                print("Removal cancelled for the selected apps.")

