import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from salient_app import database


class DictionaryDatabaseTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.db_path = self.root / "profile" / "salient_features.db"
        self.real_database_path = database.database_path\n        self.patch_path = patch.object(database, "database_path", return_value=self.db_path)
        self.patch_path.start()
        self.addCleanup(self.patch_path.stop)
        self.seed = self.root / "seed.json"
        self.seed.write_text(json.dumps({
            "entries": [{
                "id": "mug", "label": "Mug", "category": "Household",
                "visual_features": [{
                    "id": "mug-handle", "label": "Curved handle",
                    "description": "A curved handle on the side.", "visual_only": True
                }]
            }],
            "candidate_entries": [{
                "id": "car", "label": "Car", "category": "Vehicles",
                "aliases": ["automobile", "sedan"],
                "candidate_features": [{
                    "id": "car-wheels", "label": "Four round wheels",
                    "source_text": "four round wheels", "visual_only": None,
                    "review_status": "unreviewed"
                }]
            }]
        }), encoding="utf-8")
        database.initialize_database(self.seed)

    def test_platform_database_directory_defaults(self):
        with patch.object(database.platform, "system", return_value="Linux"), \
             patch.dict("os.environ", {"XDG_CONFIG_HOME": ""}):
            self.assertEqual(self.real_database_path(), Path.home() / ".config" / "SalientFeatures" / "salient_features.db")

    def test_fts5_finds_alias_and_feature_text(self):
        alias_results = database.search_dictionary("sedan")
        feature_results = database.search_dictionary("curved handle")
        self.assertEqual([item["id"] for item in alias_results], ["car"])
        self.assertEqual([item["id"] for item in feature_results], ["mug"])

    def test_candidate_submission_is_searchable_but_not_approved(self):
        item = database.add_dictionary_item({
            "label": "Garden Trowel",
            "category": "Tools",
            "description": "A small hand tool with a narrow scoop-shaped blade.",
            "source_note": "Educator submission",
            "features": ["Narrow pointed metal blade", "Short curved handle"]
        })
        self.assertFalse(item["approved"])
        self.assertEqual(item["review_status"], "needs_educator_review")
        self.assertEqual(database.search_dictionary("pointed metal blade")[0]["id"], "garden-trowel")

    def test_json_export_contains_approved_and_candidate_collections(self):
        payload = database.export_dictionary()
        self.assertEqual([item["id"] for item in payload["entries"]], ["mug"])
        self.assertEqual([item["id"] for item in payload["candidate_entries"]], ["car"])


if __name__ == "__main__":
    unittest.main()
