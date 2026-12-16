"""Checks on packages_registry.json itself."""
import json
import re
import unittest
from collections import defaultdict
from pathlib import Path

REGISTRY = json.loads((Path(__file__).resolve().parent.parent / "packages_registry.json").read_text(encoding="utf-8"))
PACKAGE_NAME = re.compile(r"[A-Za-z][A-Za-z0-9_]*(\.[A-Za-z0-9_]+)+")

# Pixels ship Google's apps as the defaults (Photos is the gallery, YouTube
# Music the music player), so the Google list may rate them more cautiously
# than other brands do.
BRANDS_WITH_OWN_RISKS = {"google"}


def entries():
    for brand, info in REGISTRY["brands"].items():
        for category in info["categories"].values():
            for package in category["packages"]:
                yield brand, package


class RegistryTest(unittest.TestCase):
    def test_packages_are_well_formed(self):
        for brand, package in entries():
            with self.subTest(brand=brand, package=package.get("name")):
                self.assertRegex(package["name"], PACKAGE_NAME)
                self.assertIn(package["risk"], REGISTRY["risk_levels"])
                self.assertTrue(package.get("description", "").strip())

    def test_no_package_twice_in_a_brand(self):
        seen = defaultdict(set)
        for brand, package in entries():
            self.assertNotIn(package["name"], seen[brand], f"{brand} lists {package['name']} twice")
            seen[brand].add(package["name"])

    def test_same_package_has_the_same_risk_across_brands(self):
        risks = defaultdict(dict)
        for brand, package in entries():
            if brand not in BRANDS_WITH_OWN_RISKS:
                risks[package["name"]][brand] = package["risk"]
        mixed = {name: by_brand for name, by_brand in risks.items() if len(set(by_brand.values())) > 1}
        self.assertEqual(mixed, {}, "the same package is rated differently by brand")


if __name__ == "__main__":
    unittest.main()
