import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts import generate_data_bundle


class ExplorerDataTests(unittest.TestCase):
    def test_registry_edits_reach_the_explorer_without_regenerating_removers(self):
        packages = [{"name": "com.example.new", "description": "New app", "risk": "caution"}]
        brand = {"name": "Example", "categories": {"tools": {"packages": packages}}}
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "packages_registry.json"
            path.write_text(json.dumps({"brands": {"example": brand}}), encoding="utf-8")
            with patch.object(generate_data_bundle, "ROOT", Path(folder)):
                entries = generate_data_bundle.load_packages()
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]["brand"], "Example")
        self.assertEqual(entries[0]["package"], "com.example.new")
        self.assertEqual(entries[0]["risk"], "caution")
