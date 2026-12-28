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
    batch = parser.add_argument_group("removing a list of packages without the menus")
    batch.add_argument("--remove", metavar="PKGS", help="comma-separated package names to remove")
    batch.add_argument("--remove-file", metavar="FILE",
                       help="file with package names: a plain list, a script copied from the web explorer, "
                            "or a backup .json written by this tool")
    batch.add_argument("--remove-safe", action="store_true",
                       help="every package the list marks SAFE for this phone's brand "
                            "(with --allow-caution, CAUTION ones too)")
    batch.add_argument("--allow-caution", action="store_true", help="also remove packages marked CAUTION")
    batch.add_argument("--allow-dangerous", action="store_true", help="also remove packages marked DANGEROUS")
    batch.add_argument("--disable", action="store_true",
                       help="turn packages off (pm disable-user) instead of uninstalling them; also applies to the menus")
    batch.add_argument("--yes", "-y", action="store_true", help="don't ask for confirmation")
    restore = parser.add_argument_group("putting removed packages back without the menus")
    restore.add_argument("--restore", metavar="PKGS", help="comma-separated package names to restore")
    restore.add_argument("--restore-file", metavar="FILE", help="file with package names, in any format --remove-file takes")
    restore.add_argument("--restore-all", action="store_true",
                         help="restore everything this tool has removed from the connected phone")
    args = parser.parse_args(argv)
    for name in ("remove", "remove_file", "restore", "restore_file", "report", "wifi_endpoint"):
        value = getattr(args, name)
        if value is not None and not value.strip():
            parser.error(f"--{name.replace('_', '-')} cannot be empty")

    removing = args.remove or args.remove_file or args.remove_safe
    restoring = args.restore or args.restore_file or args.restore_all
    if sum(map(bool, (removing, restoring, args.report))) > 1:
        parser.error("Choose only one action: remove, restore or report")
    if args.report and args.enable_tcpip:
        parser.error("--report cannot be combined with --enable-tcpip")
    return args


def run_generic_menu(remover) -> None:
    print("Available options:")
    print(f"1. List all apps and select what to {remover.action}")
    print(f"2. Manually {remover.action} by package or app name")
    print("3. Restore removed or disabled apps")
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
        sys.exit(1)

    brand = None if args.brand == 'generic' else device_info.get('detected_brand')
    disabled = remover.get_disabled_packages()
    if disabled is None:
        sys.exit("Could not check disabled apps. No report generated.")
    report = build_report(installed, PackageRegistry().registry_data, brand, device_info, disabled=disabled)
    print(format_summary(report))
    if args.report != '-':
        try:
            write_report(report, args.report)
        except OSError as exc:
            sys.exit(f"Could not save report: {exc}")
        print(f"\nReport saved to {args.report}")


def run_batch(args, detector, device_info, remover) -> int:
    """--remove / --remove-file / --remove-safe. Returns the process exit code."""
    from core.batch import PackageListError, describe_plan, parse_package_text, plan_removal, read_package_list, risk_lookup
    from core.bloatware_remover import CORE_SYSTEM_PACKAGES

    try:
        packages = parse_package_text(args.remove.replace(",", " ")) if args.remove else []
        if args.remove_file:
            packages += [p for p in read_package_list(args.remove_file) if p not in packages]
    except PackageListError as exc:
        print(exc)
        return 2
    registry = PackageRegistry()
    risks = risk_lookup(registry.registry_data)
    if args.remove_safe:
        if remover is None:
            print("There's no list for this brand, so --remove-safe has nothing to pick from.")
            return 2
        wanted = {"safe", "caution"} if args.allow_caution else {"safe"}
        brand_packages = registry.get_all_packages_flat(remover.brand.lower())
        packages += [p["name"] for p in brand_packages
                     if risks.get(p["name"]) in wanted and p["name"] not in packages]
    if not packages:
        print("No package names found.")
        return 2

    if remover is None:
        brand_label = (device_info.get('manufacturer') or 'Generic').title()
        remover = GenericRemover(brand_label, test_mode=args.test)
    remover.test_mode = remover.test_mode or args.test
    remover.disable_only = args.disable
    remover.configure_adb(detector.adb_path, detector.device_serial)
    verb = "disable" if args.disable else "remove"

    installed = remover.get_installed_packages()
    if args.test:
        installed = sorted(set(installed) | set(packages))  # no phone: pretend everything given is installed
    if not installed:
        print("Couldn't read the installed packages.")
        return 1

    plan = plan_removal(packages, installed, risks,
                        CORE_SYSTEM_PACKAGES, args.allow_caution, args.allow_dangerous)
    print("\n".join(describe_plan(plan, verb)))
    if not plan["remove"]:
        return 0
    if not args.yes:
        if not sys.stdin.isatty():
            print(f"Not a terminal: pass --yes to {verb} without confirmation.")
            return 2
        if input(f"Type 'yes' to {verb} them: ").strip().lower() != "yes":
            print("Cancelled.")
            return 0

    failed = [pkg for pkg in plan["remove"] if not remover.uninstall_package(pkg)]
    print(f"{verb.capitalize()}d {len(plan['remove']) - len(failed)} of {len(plan['remove'])}.")
    if failed:
        print("Failed: " + ", ".join(failed) + " (details in the log file)")
        return 1
    return 0


def run_restore(args, detector, device_info, remover) -> int:
    """--restore / --restore-file / --restore-all. Returns the process exit code."""
    from core.batch import PackageListError, parse_package_text, read_package_list

    if remover is None:
        brand_label = (device_info.get('manufacturer') or 'Generic').title()
        remover = GenericRemover(brand_label, test_mode=args.test)
    remover.test_mode = remover.test_mode or args.test
    remover.configure_adb(detector.adb_path, detector.device_serial)

    try:
        packages = parse_package_text(args.restore.replace(",", " ")) if args.restore else []
        if args.restore_file:
            packages += [p for p in read_package_list(args.restore_file) if p not in packages]
    except PackageListError as exc:
        print(exc)
        return 2
    if args.restore_all:
        history = [e['package'] for e in remover.history.for_device(remover.device_serial)]
        if not history:
            print("No removals recorded for this phone.")
        packages += [p for p in history if p not in packages]
    if not packages:
        if not args.restore_all:
            print("No package names found.")
            return 2
        return 0

    # Restoring only puts back apps that are still on the system image, so
    # it doesn't need the risk checks or a confirmation.
    failed = [pkg for pkg in packages if not remover.restore_package(pkg)]
    print(f"Restored {len(packages) - len(failed)} of {len(packages)}.")
    if failed:
        print("Not restored: " + ", ".join(failed) + " (not on this phone's system image, or see the log file)")
        return 1
    return 0


def main():
    args = parse_args(sys.argv[1:])

    print("Android Bloatware Remover")
    print(f"Version {VERSION}")
    print("=" * 55)
    
    if args.test:
        print("Running in TEST MODE - no actual changes will be made")
        print("=" * 55)
    
    detector = DeviceDetector(test_mode=args.test)

    if not args.test and (args.wifi_endpoint or args.wifi):
        if not detector.connect_via_wifi(endpoint=args.wifi_endpoint, pairing_host=args.wifi_pair,
                                         pairing_code=args.wifi_code):
            sys.exit(1)

    if not args.test:
        print("Detecting connected device...")
    device_info = detector.get_device_info()
    args.test = detector.test_mode
    
    if not device_info:
        if not args.test:
            print("No device detected. Please ensure:")
            print("1. Device is connected via USB")
            print("2. USB debugging is enabled")
            print("3. ADB is installed and in PATH")
            print("\nTip: Use --test flag to run in test mode without a device")
        sys.exit(1)

    if args.brand:
        device_info['detected_brand'] = args.brand

    detector.print_device_info()
    print()
    
    if args.enable_tcpip and not args.test:
        if not detector.enable_tcpip_on_current_device(port=args.tcpip_port):
            sys.exit(1)
        print(f"TCP/IP debugging enabled on port {args.tcpip_port}.")
        print("You can now connect from the same network using the device's IP address.")

    remover = None if args.brand == 'generic' else detector.get_supported_remover()

    if args.report:
        run_report(args, detector, device_info, remover)
        return

    if args.remove or args.remove_file or args.remove_safe:
        sys.exit(run_batch(args, detector, device_info, remover))

    if args.restore or args.restore_file or args.restore_all:
        sys.exit(run_restore(args, detector, device_info, remover))

    if not remover:
        # No curated list for this brand, but the generic modes still work.
        brand_label = (device_info.get('manufacturer') or device_info.get('brand') or 'this phone').title()
        print(f"There's no bloatware list for {brand_label} yet.")
        print("You can still select installed apps or search by name.")
        print("Phones with a ready-made list: " + ", ".join(DeviceDetector.supported_brands()))
        print()
        remover = GenericRemover(brand_label, test_mode=args.test)
        remover.disable_only = args.disable
        remover.configure_adb(detector.adb_path, detector.device_serial)
        run_generic_menu(remover)
        return

    if args.test:
        remover.test_mode = True
    remover.disable_only = args.disable

    brand_name = device_info.get('detected_brand', 'Unknown').title()
    mode_text = " (TEST MODE)" if args.test else ""
    print(f"Starting {brand_name} bloatware removal{mode_text}...")
    if args.disable:
        print("Packages will be disabled (pm disable-user), not uninstalled. Restore turns them back on.")
    print()

    print("Available options:")
    print("1. Review packages one by one (recommended for beginners)")
    print(f"2. List all apps and select what to {remover.action}")
    print(f"3. Manually {remover.action} by package or app name")
    print(f"4. {remover.action.capitalize()} all safe packages on the list (caution ones optional)")
    print("5. Restore removed or disabled apps")
    print("6. Exit")
    
    while True:
        choice = input("Select option (1-6): ").strip()
        
        if choice == '1':
            remover.interactive_removal()
            break
        elif choice == '2':
            print("This will list all installed applications on your device.")
            print(f"You can then select which ones to {remover.action}.")
            if input("Continue? (y/n): ").lower().strip() == 'y':
                remover.list_all_apps_removal()
            break
        elif choice == '3':
            remover.manual_package_removal()
            break
        elif choice == '4':
            remover.remove_all_listed()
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
    try:
        main()
    except EOFError:
        sys.exit("Input ended before a choice was made.")
