import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class ApprovedDictionaryTests(unittest.TestCase):
    def test_all_bundled_features_are_visual_only_and_approved(self):
        data = json.loads((ROOT / "data" / "salient_features_dictionary.json").read_text(encoding="utf-8"))
        entries = data["entries"]
        self.assertEqual(len(entries), 418)
        self.assertEqual(data["candidate_entries"], [])
        self.assertEqual(sum(len(item["visual_features"]) for item in entries), 1259)
        for item in entries:
            self.assertTrue(item["category"])
            self.assertTrue(item["description"])
            self.assertEqual(item["review_status"], "approved")
            self.assertTrue(item["source_note"])
            for feature in item["visual_features"]:
                self.assertIs(feature["visual_only"], True)
                self.assertEqual(feature["review_status"], "approved")
                self.assertTrue(feature["description"])

    def test_imported_records_retain_source_provenance_and_original_phrases(self):
        data = json.loads((ROOT / "data" / "salient_features_dictionary.json").read_text(encoding="utf-8"))
        imported = [
            item for item in data["entries"]
            if any(
                provenance["dataset"] == "user_supplied_cvi_salient_features_dictionary"
                for provenance in item.get("source_provenance", [])
            )
        ]
        self.assertEqual(len(imported), 417)
        for item in imported:
            self.assertTrue(item["source_variants"])
            self.assertIn("dictionary.md", item["source_note"])
            self.assertTrue(any(feature.get("source_text") for feature in item["visual_features"]))

    def test_dictionary_text_is_lowercase(self):
        data = json.loads((ROOT / "data" / "salient_features_dictionary.json").read_text(encoding="utf-8"))

        def assert_lower(value):
            if isinstance(value, dict):
                for child in value.values():
                    assert_lower(child)
            elif isinstance(value, list):
                for child in value:
                    assert_lower(child)
            elif isinstance(value, str):
                self.assertEqual(value, value.lower())

        assert_lower(data)


if __name__ == "__main__":
    unittest.main()
