import unittest
from unittest import mock

from device_detector import DeviceDetector


class DetectBrandTests(unittest.TestCase):
    def detect(self, brand, model, manufacturer):
        return DeviceDetector._detect_brand(brand, model, manufacturer)

    def test_manufacturer_wins_over_model_number(self):
        # OnePlus 11 on ColorOS ships with an Oppo-style CPH model number.
        self.assertEqual(self.detect("OnePlus", "CPH2449", "OnePlus"), "oneplus")
        self.assertEqual(self.detect("OPPO", "CPH2381", "OPPO"), "oppo")

    def test_honor_is_not_reported_as_huawei(self):
        self.assertEqual(self.detect("HONOR", "ANY-LX2", "HONOR"), "honor")
        self.assertEqual(self.detect("HUAWEI", "ELS-NX9", "HUAWEI"), "huawei")

    def test_sub_brands_map_to_parent(self):
        self.assertEqual(self.detect("Redmi", "23053RN02Y", "Xiaomi"), "xiaomi")
        self.assertEqual(self.detect("POCO", "22101320G", "Xiaomi"), "xiaomi")
        self.assertEqual(self.detect("iQOO", "I2203", "vivo"), "vivo")

    def test_common_devices(self):
        cases = [
            (("samsung", "SM-S911B", "samsung"), "samsung"),
            (("google", "Pixel 8 Pro", "Google"), "google"),
            (("motorola", "moto g power (2022)", "motorola"), "motorola"),
            (("Nothing", "A065", "Nothing"), "nothing"),
            (("asus", "ASUS_AI2302", "asus"), "asus"),
            (("TECNO", "TECNO CK7n", "TECNO MOBILE LIMITED"), "tecno"),
            (("Infinix", "Infinix X6833B", "INFINIX MOBILITY LIMITED"), "infinix"),
            (("Lenovo", "TB-X606F", "LENOVO"), "lenovo"),
            (("realme", "RMX3085", "realme"), "realme"),
        ]
        for args, expected in cases:
            with self.subTest(device=args):
                self.assertEqual(self.detect(*args), expected)

    def test_falls_back_to_model_when_brand_is_generic(self):
        self.assertEqual(self.detect("generic", "SM-A525F", "unknown"), "samsung")
        self.assertEqual(self.detect("generic", "RMX2001", "unknown"), "realme")

    def test_short_words_do_not_false_match(self):
        # The old patterns matched "phone", "note", "op" and "hot" anywhere.
        self.assertIsNone(self.detect("generic", "smartphone note hotspot", "unknown"))

    def test_unknown_device(self):
        self.assertIsNone(self.detect("Fairphone", "FP4", "Fairphone"))


class RemoverLookupTests(unittest.TestCase):
    def test_every_supported_brand_has_a_loadable_remover(self):
        for brand_id in DeviceDetector.REMOVERS:
            with self.subTest(brand=brand_id):
                detector = DeviceDetector(test_mode=True)
                detector.device_info = {"detected_brand": brand_id}
                with mock.patch("core.bloatware_remover.BloatwareRemover.configure_adb"):
                    remover = detector.get_supported_remover()
                self.assertIsNotNone(remover)

    def test_every_alias_points_at_a_known_remover(self):
        for alias, brand_id in DeviceDetector.MANUFACTURER_ALIASES.items():
            self.assertIn(brand_id, DeviceDetector.REMOVERS, alias)


if __name__ == "__main__":
    unittest.main()


class GenericRemoverTests(unittest.TestCase):
    def test_unsupported_phone_gets_generic_menu(self):
        import io
        import main
        with mock.patch("sys.argv", ["main.py", "--test", "--brand", "generic"]), \
             mock.patch("builtins.input", side_effect=["4"]), \
             mock.patch("sys.stdout", new_callable=io.StringIO) as out:
            main.main()
        self.assertIn("no bloatware list", out.getvalue())
        self.assertIn("List all apps", out.getvalue())
