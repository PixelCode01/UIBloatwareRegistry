import os
import tempfile
import unittest
from unittest import mock

from core.bloatware_remover import CORE_SYSTEM_PACKAGES, parse_selection
from core.generic_remover import GenericRemover


class ParseSelectionTests(unittest.TestCase):
    def test_numbers_and_ranges(self) -> None:
        self.assertEqual(parse_selection("1,3,5-8,12", 20), [1, 3, 5, 6, 7, 8, 12])

    def test_all(self) -> None:
        self.assertEqual(parse_selection(" ALL ", 3), [1, 2, 3])

    def test_duplicates_and_spaces(self) -> None:
        self.assertEqual(parse_selection(" 2 , 2, 1-2 ,", 5), [1, 2])

    def test_reversed_range(self) -> None:
        self.assertEqual(parse_selection("4-2", 5), [2, 3, 4])

    def test_out_of_range_is_dropped(self) -> None:
        self.assertEqual(parse_selection("0,3,9", 3), [3])

    def test_bad_input_raises(self) -> None:
        for text in ("abc", "1-x", "1-2-3"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                parse_selection(text, 5)


class ListAllAppsTests(unittest.TestCase):
    def test_manual_search_excludes_core_packages_but_keeps_similar_names(self):
        remover = GenericRemover("Test", test_mode=True)
        installed = ["com.android.phone", "com.android.phone.extra", "com.android.phone.helper"]
        with mock.patch.object(remover, "get_installed_packages", return_value=installed), \
             mock.patch("builtins.input", side_effect=["com.android.phone", "all", "n", "y", "n"]), \
             mock.patch.object(remover, "remove_packages") as remove:
            remover.manual_package_removal()
        remove.assert_called_once()
        self.assertCountEqual(remove.call_args.args[0], ["com.android.phone.extra", "com.android.phone.helper"])

    def test_android_packages_are_listed(self) -> None:
        """Only the exact core packages are hidden, not everything containing 'android'."""
        remover = GenericRemover("Test", test_mode=True)
        installed = ["android", "com.android.systemui", "com.google.android.youtube",
                     "com.android.chrome", "com.facebook.katana"]
        printed = []
        with mock.patch.object(remover, "get_installed_packages", return_value=installed), \
             mock.patch("builtins.input", return_value="none"), \
             mock.patch("builtins.print", side_effect=lambda *a, **k: printed.append(" ".join(map(str, a)))):
            remover.list_all_apps_removal()

        listed = [line for line in printed if line.strip().startswith("Package:")]
        packages = {line.split("Package:")[1].strip() for line in listed}
        self.assertEqual(packages, {"com.google.android.youtube", "com.android.chrome", "com.facebook.katana"})
        self.assertTrue(CORE_SYSTEM_PACKAGES.isdisjoint(packages))


if __name__ == "__main__":
    unittest.main()


class FakeResult:
    def __init__(self, stdout="", stderr="", returncode=0):
        self.stdout, self.stderr, self.returncode = stdout, stderr, returncode


class RemovalHistoryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        from core.removal_history import RemovalHistory
        self.history = RemovalHistory(os.path.join(self.tmp.name, "removed.json"))

    def test_record_and_forget(self) -> None:
        self.history.record("com.a", "Samsung", "SER1")
        self.history.record("com.b", "Samsung", "SER1")
        self.history.record("com.a", "Samsung", "SER1")  # recorded again, not duplicated
        self.history.record("com.c", "Samsung", "SER2")
        self.assertEqual(sorted(e["package"] for e in self.history.for_device("SER1")), ["com.a", "com.b"])

        self.history.forget("com.a", "SER1")
        self.assertEqual([e["package"] for e in self.history.for_device("SER1")], ["com.b"])
        self.assertEqual(len(self.history.load()), 2)

    def test_restore_list_handles_bad_dates_and_duplicate_entries(self):
        import json
        with open(self.history.path, "w") as f:
            json.dump([
                {"package": "com.a", "removed_at": None},
                {"package": "com.b", "removed_at": "2025-02-01", "method": "disable"},
                {"package": "com.b", "removed_at": "2025-01-01"},
                {"package": ""},
            ], f)
        entries = self.history.for_device("SER1")
        self.assertEqual([e["package"] for e in entries], ["com.b", "com.a"])
        self.assertEqual(entries[1]["removed_at"], "")
        self.assertEqual(self.history.method_for("com.b", "SER1"), "disable")

    def test_corrupt_file_reads_as_empty(self) -> None:
        with open(self.history.path, "w") as f:
            f.write("{oops")
        self.assertEqual(self.history.load(), [])
        self.history.record("com.a", "Xiaomi")
        self.assertEqual(len(self.history.load()), 1)


class UninstallAndRestoreTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        from core.removal_history import RemovalHistory
        self.remover = GenericRemover("Test")
        self.remover.device_serial = "SER1"
        self.remover.history = RemovalHistory(os.path.join(self.tmp.name, "removed.json"))
        self.calls = []

    def fake_adb(self, responses):
        def run(args, **kwargs):
            self.calls.append(args)
            return responses.pop(0)
        return mock.patch.object(self.remover, "_run_adb", side_effect=run)

    def test_core_packages_are_protected_in_both_modes(self):
        with self.fake_adb([]):
            for disable in (False, True):
                self.remover.disable_only = disable
                self.assertFalse(self.remover.uninstall_package("com.android.phone"))

    def test_disable_only_lists_enabled_packages(self):
        self.remover.disable_only = True
        with self.fake_adb([FakeResult("package:com.x")]):
            self.assertEqual(self.remover.get_installed_packages(), ["com.x"])
        self.assertEqual(self.calls[0], ["shell", "pm", "list", "packages", "-e", "--user", "0"])

    def test_missing_restore_command_blocks_uninstall(self):
        with self.fake_adb([FakeResult("uninstall"), FakeResult("pm uninstall"),
                            FakeResult("Unknown command: install-existing", returncode=1)]):
            self.assertFalse(self.remover.uninstall_package("com.x"))
            self.assertFalse(self.remover.uninstall_package("com.y"))
        self.assertEqual(self.calls, [
            ["shell", "cmd", "package", "help"],
            ["shell", "pm", "help"],
            ["shell", "cmd", "package", "install-existing"],
        ])
        self.assertEqual(self.remover.history.load(), [])

    def test_android_nine_omits_install_existing_from_help(self):
        with self.fake_adb([FakeResult("uninstall"), FakeResult("pm uninstall"),
                            FakeResult("", "Error: package name not specified", returncode=1),
                            FakeResult("Success")]):
            self.assertTrue(self.remover.uninstall_package("com.x"))
        self.assertEqual(self.calls[-2], ["shell", "cmd", "package", "install-existing"])
        self.assertEqual(self.calls[-1], ["shell", "pm", "uninstall", "--user", "0", "com.x"])

    def test_pm_restore_support_is_checked_once_per_phone(self):
        with self.fake_adb([FakeResult(""), FakeResult("pm install-existing PACKAGE"),
                            FakeResult("Success"), FakeResult("Success")]):
            self.assertTrue(self.remover.uninstall_package("com.x"))
            self.assertTrue(self.remover.uninstall_package("com.y"))
        self.assertEqual(self.calls[-1], ["shell", "pm", "uninstall", "--user", "0", "com.y"])

        self.calls.clear()
        self.remover.configure_adb("adb", "SER2")
        with self.fake_adb([FakeResult("uninstall"), FakeResult("pm uninstall"),
                            FakeResult("Unknown command: install-existing", returncode=1)]):
            self.assertFalse(self.remover.uninstall_package("com.z"))
        self.assertNotIn(["shell", "pm", "uninstall", "--user", "0", "com.z"], self.calls)
        self.assertEqual(self.remover.history.for_device("SER2"), [])

    def test_stderr_is_not_an_uninstall_success(self):
        with self.fake_adb([FakeResult("install-existing PACKAGE"), FakeResult("", "Failure [not installed for 0]")]):
            self.assertFalse(self.remover.uninstall_package("com.x"))
        self.assertEqual(self.remover.history.load(), [])

    def test_restore_survives_history_write_failure(self):
        with self.fake_adb([FakeResult("Package com.x installed for user: 0")]), \
             mock.patch.object(self.remover.history, "forget", side_effect=OSError("read only")):
            self.assertTrue(self.remover.restore_package("com.x"))

    def test_successful_uninstall_is_recorded(self) -> None:
        with self.fake_adb([FakeResult("install-existing PACKAGE"), FakeResult("Success")]):
            self.assertTrue(self.remover.uninstall_package("com.facebook.katana"))
        self.assertEqual([e["package"] for e in self.remover.history.load()], ["com.facebook.katana"])

    def test_failed_uninstall_is_not_recorded(self) -> None:
        with self.fake_adb([FakeResult("install-existing PACKAGE"), FakeResult("Failure [not installed for 0]", returncode=1)]):
            self.assertFalse(self.remover.uninstall_package("com.x"))
        self.assertEqual(self.remover.history.load(), [])

    def test_restore_uses_install_existing_and_clears_history(self) -> None:
        self.remover.history.record("com.x", "Test", "SER1")
        with self.fake_adb([FakeResult("Package com.x installed for user: 0")]):
            self.assertTrue(self.remover.restore_package("com.x"))
        self.assertEqual(self.calls[0], ["shell", "cmd", "package", "install-existing", "--user", "0", "com.x"])
        self.assertEqual(self.remover.history.load(), [])

    def test_restore_falls_back_to_pm_on_old_android(self) -> None:
        with self.fake_adb([FakeResult("Unknown command: install-existing", returncode=255),
                            FakeResult("Package com.x installed for user: 0")]):
            self.assertTrue(self.remover.restore_package("com.x"))
        self.assertEqual(self.calls[1][:3], ["shell", "pm", "install-existing"])

    def test_disable_mode_turns_the_package_off_and_restore_turns_it_on(self) -> None:
        self.remover.disable_only = True
        with self.fake_adb([FakeResult("Package com.x new state: disabled-user")]):
            self.assertTrue(self.remover.uninstall_package("com.x"))
        self.assertEqual(self.calls[0], ["shell", "pm", "disable-user", "--user", "0", "com.x"])
        self.assertEqual(self.remover.history.method_for("com.x", "SER1"), "disable")

        self.remover.disable_only = False  # restore goes by the history, not the current mode
        with self.fake_adb([FakeResult("Package com.x new state: enabled")]):
            self.assertTrue(self.remover.restore_package("com.x"))
        self.assertEqual(self.calls[1], ["shell", "pm", "enable", "--user", "0", "com.x"])
        self.assertEqual(self.remover.history.load(), [])

    def test_failed_disable_is_not_recorded(self) -> None:
        self.remover.disable_only = True
        with self.fake_adb([FakeResult("", "Exception: Cannot disable a protected package", returncode=255)]):
            self.assertFalse(self.remover.uninstall_package("com.example.protected"))
        self.assertEqual(self.remover.history.load(), [])

    def test_disabled_packages_are_read_from_pm(self) -> None:
        with self.fake_adb([FakeResult("package:com.a\npackage:com.b\n")]):
            self.assertEqual(self.remover.get_disabled_packages(), ["com.a", "com.b"])
        self.assertEqual(self.calls[0], ["shell", "pm", "list", "packages", "-d", "--user", "0"])

    def test_old_history_entries_count_as_uninstalls(self) -> None:
        import json
        with open(self.remover.history.path, "w") as f:
            json.dump([{"package": "com.x", "brand": "Test", "device": "SER1"}], f)
        self.assertEqual(self.remover.history.method_for("com.x", "SER1"), "uninstall")

    def test_restore_failure(self) -> None:
        with self.fake_adb([FakeResult("Error: package com.nope doesn't exist", returncode=1)]):
            self.assertFalse(self.remover.restore_package("com.nope"))
        self.assertEqual(len(self.calls), 1)

    def test_restore_menu_by_number(self) -> None:
        self.remover.history.record("com.a", "Test", "SER1")
        self.remover.history.record("com.b", "Test", "SER1")
        with mock.patch.object(self.remover, "check_device_connection", return_value=True), \
             mock.patch.object(self.remover, "restore_package", return_value=True) as restore, \
             mock.patch("builtins.input", return_value="all"), \
             mock.patch("builtins.print"):
            self.remover.restore_removed_packages()
        self.assertEqual(sorted(c.args[0] for c in restore.call_args_list), ["com.a", "com.b"])


class BulkRemovalTests(unittest.TestCase):
    def setUp(self) -> None:
        self.remover = GenericRemover("Test")
        self.remover.packages = {'categories': {
            'social': [
                {'name': 'com.safe.a', 'risk': 'safe'},
                {'name': 'com.caution.b', 'risk': 'caution'},
                {'name': 'com.danger.c', 'risk': 'dangerous'},
                {'name': 'com.safe.missing', 'risk': 'safe'},
            ],
            'other': [{'name': 'com.safe.a', 'risk': 'safe'}],
        }}
        self.installed = ['com.safe.a', 'com.caution.b', 'com.danger.c', 'com.user.app']

    def test_safe_only_skips_caution_dangerous_and_missing(self) -> None:
        result = self.remover.bulk_removal_candidates(self.installed, include_caution=False)
        self.assertEqual(result['remove'], ['com.safe.a'])
        self.assertEqual(result['skipped_caution'], ['com.caution.b'])
        self.assertEqual(result['skipped_dangerous'], ['com.danger.c'])

    def test_caution_included_on_request_but_never_dangerous(self) -> None:
        result = self.remover.bulk_removal_candidates(self.installed, include_caution=True)
        self.assertEqual(result['remove'], ['com.safe.a', 'com.caution.b'])
        self.assertEqual(result['skipped_dangerous'], ['com.danger.c'])

    def run_menu(self, answers):
        with mock.patch.object(self.remover, "check_device_connection", return_value=True), \
             mock.patch.object(self.remover, "get_installed_packages", return_value=self.installed), \
             mock.patch.object(self.remover, "remove_packages") as remove, \
             mock.patch("builtins.input", side_effect=answers), \
             mock.patch("builtins.print"):
            self.remover.remove_all_listed()
        return remove

    def test_menu_removes_selection_after_confirmation(self) -> None:
        remove = self.run_menu(["y", "n", "yes"])
        remove.assert_called_once_with(['com.safe.a', 'com.caution.b'], skip_connection_check=True)

    def test_menu_cancel(self) -> None:
        remove = self.run_menu(["n", "n", "no"])
        remove.assert_not_called()
