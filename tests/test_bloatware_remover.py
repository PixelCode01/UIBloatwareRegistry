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
