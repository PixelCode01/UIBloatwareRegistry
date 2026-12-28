"""Read-only integration test for a connected Android device or emulator."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from core.adb_utils import list_devices, resolve_adb_path, run_command

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(os.environ.get("UIBR_TEST_ANDROID") == "1", "requires a connected Android device")
class AndroidReportTests(unittest.TestCase):
    def test_report_matches_package_manager(self):
        adb = resolve_adb_path()
        devices = list_devices(adb)
        self.assertEqual(len(devices), 1, "Connect exactly one device for this test")
        device = devices[0]
        self.assertEqual(device.state, "device", "Authorize USB debugging first")

        def packages(*flags):
            result = run_command(adb, ["shell", "pm", "list", "packages", *flags, "--user", "0"],
                                 device_serial=device.serial, timeout=60)
            return {line.removeprefix("package:") for line in result.stdout.splitlines()
                    if line.startswith("package:")}

        installed = packages()
        self.assertIn("android", installed)
        disabled = packages("-d")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "report.json"
            subprocess.run([sys.executable, str(ROOT / "main.py"), "--report", str(path)],
                           cwd=folder, stdin=subprocess.DEVNULL, timeout=150, check=True)
            report = json.loads(path.read_text(encoding="utf-8"))

        registry = json.loads((ROOT / "packages_registry.json").read_text(encoding="utf-8"))
        listed = {pkg["name"] for brand in registry["brands"].values()
                  for category in brand["categories"].values() for pkg in category["packages"]}
        self.assertEqual(report["installed_count"], len(installed))
        self.assertEqual({p["package"] for p in report["packages"]}, (installed & listed) - disabled)
        self.assertEqual({p["package"] for p in report["disabled"]}, disabled & listed)
