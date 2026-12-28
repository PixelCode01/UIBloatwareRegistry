import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import main
from core import adb_utils as adb
from core.batch import PackageListError, read_package_list
from core.generic_remover import GenericRemover
from core.removal_history import RemovalHistory
from device_detector import DeviceDetector


class CliSafetyTests(unittest.TestCase):
    def test_conflicting_or_empty_actions(self):
        cases = [
            ["--remove", "com.a", "--restore-all"],
            ["--remove-safe", "--report"],
            ["--report", "--enable-tcpip"],
            ["--remove", ""],
        ]
        for args in cases:
            with self.subTest(args=args), patch("sys.stderr", io.StringIO()), self.assertRaises(SystemExit):
                main.parse_args(args)

    def test_test_mode_skips_wifi(self):
        with patch("sys.argv", ["main.py", "--test", "--wifi-endpoint", "phone", "--report"]), \
             patch.object(DeviceDetector, "connect_via_wifi") as connect:
            main.main()
        connect.assert_not_called()

    def test_connection_failure_stops_detection(self):
        with patch("sys.argv", ["main.py", "--wifi-endpoint", "phone"]), \
             patch.object(DeviceDetector, "connect_via_wifi", return_value=False), \
             patch.object(DeviceDetector, "get_device_info", return_value=None) as detect, \
             self.assertRaises(SystemExit) as error:
            main.main()
        self.assertEqual(error.exception.code, 1)
        detect.assert_not_called()

    def test_package_file_encoding(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "packages.txt"
            path.write_text("com.example.app", encoding="utf-8-sig")
            self.assertEqual(read_package_list(str(path)), ["com.example.app"])
            path.write_bytes(b"\xff")
            with self.assertRaises(PackageListError):
                read_package_list(str(path))

    def test_disable_menu_names_the_action(self):
        with patch("sys.argv", ["main.py", "--test", "--brand", "generic", "--disable"]), \
             patch("builtins.input", return_value="4"), patch("sys.stdout", io.StringIO()) as output:
            main.main()
        self.assertIn("select what to disable", output.getvalue())

    def test_report_write_error(self):
        with tempfile.TemporaryDirectory() as folder, \
             patch("sys.argv", ["main.py", "--test", "--report", folder]), \
             self.assertRaises(SystemExit):
            main.main()


class ConnectionTests(unittest.TestCase):
    def test_refused_connection_with_zero_exit_status(self):
        from subprocess import CompletedProcess
        result = CompletedProcess([], 0, "failed to connect: Connection refused", "")
        with patch.object(adb, "run_command", return_value=result), \
             patch.object(adb, "list_devices", return_value=[]) as devices, patch("time.sleep"):
            with self.assertRaises(adb.ADBCommandError):
                adb.connect_wifi_device("adb", "phone:5555")
        devices.assert_not_called()

    def test_offline_target_is_not_ready(self):
        from subprocess import CompletedProcess
        result = CompletedProcess([], 0, "connected to phone:5555", "")
        device = adb.DeviceState("phone:5555", "offline")
        with patch.object(adb, "run_command", return_value=result), \
             patch.object(adb, "list_devices", return_value=[device]), patch("time.sleep"):
            with self.assertRaises(adb.DeviceSelectionError):
                adb.connect_wifi_device("adb", device.serial)
            device.state = "device"
            self.assertEqual(adb.connect_wifi_device("adb", device.serial), device)

    def test_disconnected_target_never_switches_to_usb(self):
        devices = [adb.DeviceState("usb", "device")]
        detector = DeviceDetector()
        remover = GenericRemover()
        detector.adb_path = remover.adb_path = "adb"
        detector.device_serial = remover.device_serial = "phone:5555"
        with patch("device_detector.list_devices", return_value=devices), \
             patch.object(detector, "_get_prop", return_value="samsung") as prop:
            self.assertIsNone(detector.get_device_info())
        prop.assert_not_called()
        with patch("core.bloatware_remover.list_devices", return_value=devices):
            self.assertFalse(remover.check_device_connection())
        with patch.object(adb, "list_devices", return_value=devices), self.assertRaises(adb.DeviceSelectionError):
            adb.find_authorized_device("adb", preferred_serial="phone:5555")

    def test_offline_device_only_prompts_once_for_wifi(self):
        detector = DeviceDetector()
        detector.adb_path = "adb"
        with patch("device_detector.list_devices", return_value=[adb.DeviceState("usb", "offline")]), \
             patch("builtins.input", side_effect=["n", "quit"]):
            self.assertIsNone(detector.get_device_info())


class HistoryTests(unittest.TestCase):
    def test_no_serial_does_not_select_other_phones(self):
        with tempfile.TemporaryDirectory() as folder:
            history = RemovalHistory(str(Path(folder) / "history.json"))
            history.record("com.a", "Test", "phone")
            self.assertEqual(history.for_device(None), [])
            history.record("com.b", "Test")
            self.assertEqual([entry["package"] for entry in history.for_device(None)], ["com.b"])

    def test_device_specific_method_wins_over_legacy_entry(self):
        with tempfile.TemporaryDirectory() as folder:
            history = RemovalHistory(str(Path(folder) / "history.json"))
            history.record("com.a", "Test")
            history.record("com.a", "Test", "first", method="disable")
            history.record("com.a", "Test", "second")
            self.assertEqual(len(history.for_device("first")), 1)
            self.assertEqual(history.method_for("com.a", "first"), "disable")
            history.forget("com.a", "first")
            self.assertEqual(history.for_device("first"), [])
            self.assertEqual(len(history.for_device("second")), 1)
