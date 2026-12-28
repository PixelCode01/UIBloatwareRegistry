import json
import os
import tempfile
import unittest

from core.report import build_report, format_summary, to_markdown, write_report

REGISTRY = {
    'brands': {
        'samsung': {'name': 'Samsung', 'categories': {
            'bixby': {'name': 'Bixby', 'packages': [
                {'name': 'com.samsung.bixby', 'description': 'Bixby', 'risk': 'safe'},
                {'name': 'com.shared.app', 'description': 'Samsung description', 'risk': 'caution'},
            ]}}},
        'xiaomi': {'name': 'Xiaomi', 'categories': {
            'social': {'name': 'Social', 'packages': [
                {'name': 'com.facebook.katana', 'description': 'Facebook', 'risk': 'safe'},
                {'name': 'com.shared.app', 'description': 'Xiaomi description', 'risk': 'safe'},
                {'name': 'com.android.phone', 'description': 'Phone | dialer', 'risk': 'dangerous'},
            ]}}},
    }
}


class ReportTests(unittest.TestCase):
    def setUp(self):
        installed = ['com.samsung.bixby', 'com.facebook.katana', 'com.shared.app',
                     'com.android.phone', 'com.example.unlisted', 'com.samsung.bixby']
        self.report = build_report(installed, REGISTRY, 'samsung', {'manufacturer': 'samsung', 'model': 'S23', 'serial': 'x'})

    def test_counts_and_cross_brand_matches(self):
        self.assertEqual(self.report['installed_count'], 5)
        self.assertEqual(self.report['listed_count'], 4)
        self.assertEqual(self.report['by_risk'], {'safe': 2, 'caution': 1, 'dangerous': 1})
        facebook = next(e for e in self.report['packages'] if e['package'] == 'com.facebook.katana')
        self.assertEqual(facebook['listed_under'], 'Xiaomi')

    def test_lower_brand_rating_does_not_hide_caution(self):
        report = build_report(['com.shared.app'], REGISTRY, 'xiaomi')
        self.assertEqual(report['packages'][0]['listed_under'], 'Xiaomi')
        self.assertEqual(report['by_risk']['caution'], 1)
        self.assertNotIn("Safe to remove:", format_summary(report))

    def test_own_brand_entry_wins(self):
        shared = next(e for e in self.report['packages'] if e['package'] == 'com.shared.app')
        self.assertEqual((shared['risk'], shared['listed_under']), ('caution', 'Samsung'))

    def test_sorted_by_risk_and_device_fields_filtered(self):
        self.assertEqual([e['risk'] for e in self.report['packages']], ['safe', 'safe', 'caution', 'dangerous'])
        self.assertEqual(self.report['device'], {'manufacturer': 'samsung', 'model': 'S23'})

    def test_summary_and_markdown(self):
        self.assertIn('5 apps installed, 4 of them', format_summary(self.report))
        md = to_markdown(self.report)
        self.assertIn('# Bloatware report: samsung S23', md)
        self.assertIn('Phone \\| dialer', md)

    def test_disabled_apps_are_listed_apart(self):
        report = build_report(['com.samsung.bixby', 'com.facebook.katana'], REGISTRY, 'samsung',
                              disabled=['com.facebook.katana', 'com.not.installed'])
        self.assertEqual([e['package'] for e in report['packages']], ['com.samsung.bixby'])
        self.assertEqual(report['by_risk']['safe'], 1)
        self.assertEqual([e['package'] for e in report['disabled']], ['com.facebook.katana'])
        self.assertIn('1 already disabled', format_summary(report))
        self.assertIn('- `com.facebook.katana` (safe)', to_markdown(report))
        self.assertNotIn('already disabled', format_summary(self.report))

    def test_write_json_and_markdown(self):
        with tempfile.TemporaryDirectory() as tmp:
            json_path = os.path.join(tmp, 'r.json')
            md_path = os.path.join(tmp, 'r.md')
            write_report(self.report, json_path)
            write_report(self.report, md_path)
            with open(json_path) as f:
                self.assertEqual(json.load(f)['listed_count'], 4)
            with open(md_path) as f:
                self.assertTrue(f.read().startswith('# Bloatware report'))


class ReportCliTests(unittest.TestCase):
    def test_report_flag_in_test_mode(self):
        import io
        from unittest import mock
        import main
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, 'report.json')
            with mock.patch('sys.argv', ['main.py', '--test', '--brand', 'xiaomi', '--report', path]), \
                 mock.patch('sys.stdout', new_callable=io.StringIO) as out:
                main.main()
            self.assertIn('of them are in the registry', out.getvalue())
            with open(path) as f:
                data = json.load(f)
            self.assertEqual(data['brand_list'], 'xiaomi')
            self.assertGreater(data['listed_count'], 0)


if __name__ == '__main__':
    unittest.main()


class RegistryEditTests(unittest.TestCase):
    def test_add_rejects_duplicates_across_categories_and_keeps_newline(self):
        import shutil
        from core.package_registry import PackageRegistry
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, 'reg.json')
            with open(path, 'w') as f:
                json.dump(REGISTRY, f)
            reg = PackageRegistry(path)
            pkg = {'name': 'com.samsung.bixby', 'description': 'again', 'risk': 'safe'}
            self.assertFalse(reg.add_package('samsung', 'other_category', dict(pkg)))
            self.assertTrue(reg.add_package('samsung', 'other_category', dict(pkg, name='com.new.app')))
            reg.save_registry()
            with open(path) as f:
                self.assertTrue(f.read().endswith('}\n'))
