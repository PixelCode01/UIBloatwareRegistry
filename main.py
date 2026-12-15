#!/usr/bin/env python3
from __future__ import annotations

import argparse
import sys
from device_detector import DeviceDetector
from core.adb_utils import DEFAULT_TCPIP_PORT
from core.generic_remover import GenericRemover
from core.package_registry import PackageRegistry
from core.report import build_report, format_summary, write_report

try:
    from version import get_version
    VERSION = get_version()
except ImportError:
    VERSION = "1.0.0"

def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Android Bloatware Remover")
    parser.add_argument("--test", "-t", action="store_true", help="Run without executing adb commands")
    parser.add_argument(
        "--brand",
        choices=sorted(DeviceDetector.REMOVERS) + ["generic"],
        help="Use this brand's package list instead of the detected one (handy with --test); "
             "'generic' tries the mode used for phones without a list"
    )
    parser.add_argument(
        "--report",
        nargs="?",
        const="-",
        metavar="FILE",
        help="print which listed packages are installed and exit; give a .md or .json file to save it"
    )
    parser.add_argument("--wifi", action="store_true", help="Prompt for Wi-Fi ADB connection before detection")
    parser.add_argument("--wifi-endpoint", help="Connect to a Wi-Fi ADB endpoint (IP:port)")
    parser.add_argument("--wifi-pair", help="Pairing IP:port for Wi-Fi debugging")
    parser.add_argument("--wifi-code", help="Pairing code for Wi-Fi debugging")
    parser.add_argument("--enable-tcpip", action="store_true", help="Enable TCP/IP mode on the detected device")
    parser.add_argument(
        "--tcpip-port",
        type=int,
        default=DEFAULT_TCPIP_PORT,
        help=f"Port to use when enabling TCP/IP mode (default {DEFAULT_TCPIP_PORT})"
    )
    return parser.parse_args(argv)


def run_generic_menu(remover) -> None:
    print("Available options:")
    print("1. List all apps and select what to remove")
    print("2. Manually remove by package or app name")
    print("3. Restore removed apps")
    print("4. Exit")

    while True:
        choice = input("Select option (1-4): ").strip()
        if choice == '1':
            remover.list_all_apps_removal()
            break
        elif choice == '2':
            remover.manual_package_removal()
            break
        elif choice == '3':
            remover.restore_removed_packages()
            break
        elif choice in ('4', 'q', 'exit'):
            print("Exiting...")
            break
        else:
            print("Invalid choice. Please select 1, 2, 3 or 4.")


def run_report(args, detector, device_info, remover) -> None:
    if remover is None:
        brand_label = (device_info.get('manufacturer') or 'Generic').title()
        remover = GenericRemover(brand_label, test_mode=args.test)
    remover.test_mode = remover.test_mode or args.test
    remover.configure_adb(detector.adb_path, detector.device_serial)

    installed = remover.get_installed_packages()
    if not installed:
        print("Couldn't read the installed packages.")
        return

    brand = None if args.brand == 'generic' else device_info.get('detected_brand')
    report = build_report(installed, PackageRegistry().registry_data, brand, device_info)
    print(format_summary(report))
    if args.report != '-':
        write_report(report, args.report)
        print(f"\nReport saved to {args.report}")


def main():
    args = parse_args(sys.argv[1:])

    print("Android Bloatware Remover")
    print(f"Version {VERSION}")
    print("=" * 55)
    
    if args.test:
        print("Running in TEST MODE - no actual changes will be made")
        print("=" * 55)
    
    detector = DeviceDetector(test_mode=args.test)

    if args.wifi_endpoint:
        detector.connect_via_wifi(
            endpoint=args.wifi_endpoint,
            pairing_host=args.wifi_pair,
            pairing_code=args.wifi_code
        )
    elif args.wifi and not args.test:
        detector.connect_via_wifi()
    
    if not args.test:
        print("Detecting connected device...")
    device_info = detector.get_device_info()
    
    if not device_info:
        if not args.test:
            print("No device detected. Please ensure:")
            print("1. Device is connected via USB")
            print("2. USB debugging is enabled")
            print("3. ADB is installed and in PATH")
            print("\nTip: Use --test flag to run in test mode without a device")
        return
    
    if args.brand:
        device_info['detected_brand'] = args.brand

    detector.print_device_info()
    print()
    
    if args.enable_tcpip and not args.test:
        if detector.enable_tcpip_on_current_device(port=args.tcpip_port):
            print(f"TCP/IP debugging enabled on port {args.tcpip_port}.")
            print("You can now connect from the same network using the device's IP address.")

    remover = None if args.brand == 'generic' else detector.get_supported_remover()

    if args.report:
        run_report(args, detector, device_info, remover)
        return

    if not remover:
        # No curated list for this brand, but the generic modes still work.
        brand_label = (device_info.get('manufacturer') or device_info.get('brand') or 'this phone').title()
        print(f"There's no bloatware list for {brand_label} yet.")
        print("You can still pick apps from everything installed, or remove a package by name.")
        print("Phones with a ready-made list: " + ", ".join(DeviceDetector.supported_brands()))
        print()
        remover = GenericRemover(brand_label, test_mode=args.test)
        remover.configure_adb(detector.adb_path, detector.device_serial)
        run_generic_menu(remover)
        return

    if args.test:
        remover.test_mode = True

    brand_name = device_info.get('detected_brand', 'Unknown').title()
    mode_text = " (TEST MODE)" if args.test else ""
    print(f"Starting {brand_name} bloatware removal{mode_text}...")
    print()

    print("Available options:")
    print("1. Interactive removal (recommended for beginners)")
    print("2. List all apps and select what to remove")
    print("3. Manually remove by package or app name")
    print("4. Remove all configured packages (advanced users)")
    print("5. Restore removed apps")
    print("6. Exit")
    
    while True:
        choice = input("Select option (1-6): ").strip()
        
        if choice == '1':
            remover.interactive_removal()
            break
        elif choice == '2':
            print("This will list all installed applications on your device.")
            print("You can then select which ones to remove.")
            if input("Continue? (y/n): ").lower().strip() == 'y':
                remover.list_all_apps_removal()
            break
        elif choice == '3':
            remover.manual_package_removal()
            break
        elif choice == '4':
            warning_text = "TEST MODE: This will simulate removing" if args.test else "WARNING: This will remove"
            print(f"{warning_text} ALL configured bloatware packages.")
            if not args.test:
                print("This action cannot be easily undone.")
            
            confirm_text = "yes" if not args.test else "y"
            confirm = input(f"Are you sure you want to continue? (type '{confirm_text}' to confirm): ")
            
            if (args.test and confirm.lower() == 'y') or (not args.test and confirm.lower() == 'yes'):
                remover.remove_packages()
            else:
                print("Operation cancelled.")
            break
        elif choice == '5':
            remover.restore_removed_packages()
            break
        elif choice in ('6', 'q', 'exit'):
            print("Exiting...")
            break
        else:
            print("Invalid choice. Please select 1 to 6.")

if __name__ == "__main__":
    main()