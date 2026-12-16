import os
import stat
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from core import adb_utils


class ResolveAdbPathTests(unittest.TestCase):
    def test_prefers_environment_variable(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            adb_stub = Path(tmp) / ("adb.exe" if os.name == "nt" else "adb")
            adb_stub.write_bytes(b"")

            os.chmod(adb_stub, adb_stub.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

            with mock.patch.dict(os.environ, {"ADB_PATH": str(adb_stub)}):
                with mock.patch("os.access", return_value=True):
                    resolved = adb_utils.resolve_adb_path()

        self.assertEqual(Path(resolved), adb_stub)


class ParseDevicesOutputTests(unittest.TestCase):
    def test_parses_authorized_and_unauthorized_devices(self) -> None:
        output = (
            "List of devices attached\n"
            "R52M802RV9B\tdevice product:d2sxeea model:SM_S911B\n"
            "emulator-5554\tunauthorized\n"
            "* daemon not running; starting now at tcp:5037\n"
            "* daemon started successfully\n"
        )

        devices = adb_utils.parse_devices_output(output)

        self.assertEqual(len(devices), 2)
        self.assertEqual(devices[0].serial, "R52M802RV9B")
        self.assertEqual(devices[0].state, "device")
        self.assertIn("product:d2sxeea", devices[0].details)
        self.assertEqual(devices[1].serial, "emulator-5554")
        self.assertEqual(devices[1].state, "unauthorized")


if __name__ == "__main__":
    unittest.main()


class PlatformToolsLocationTests(unittest.TestCase):
    def test_frozen_build_keeps_download_next_to_executable(self) -> None:
        from core import adb_utils
        with mock.patch.object(adb_utils.sys, "frozen", True, create=True), \
             mock.patch.object(adb_utils.sys, "executable", "/opt/tool/android-bloatware-remover"):
            self.assertEqual(adb_utils._platform_tools_directory(),
                             adb_utils.Path("/opt/tool/platform-tools").resolve())

    def test_source_checkout_uses_project_folder(self) -> None:
        from core import adb_utils
        expected = adb_utils.Path(adb_utils.__file__).resolve().parent.parent / "platform-tools"
        self.assertEqual(adb_utils._platform_tools_directory(), expected)
