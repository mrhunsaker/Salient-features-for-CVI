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
        self.real_database_path = database.database_path
        self.patch_path = patch.object(database, "database_path", return_value=self.db_path)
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

    def test_approved_dictionary_entry_keeps_all_features_for_generation(self):
        features = [
            {"id": f"bus-feature-{index}", "label": f"Visible feature {index}",
             "description": f"Description {index}.", "visual_only": index % 2 == 0}
            for index in range(1, 7)
        ]
        self.seed.write_text(json.dumps({
            "entries": [{
                "id": "school-bus", "label": "School Bus", "category": "Vehicles",
                "visual_features": features
            }],
            "candidate_entries": []
        }), encoding="utf-8")
        database.initialize_database(self.seed)

        approved = next(item for item in database.get_approved_entries()
                        if item["id"] == "school-bus")
        self.assertEqual(len(approved["visual_features"]), 6)
        self.assertTrue(all(feature["approved_for_generation"]
                            for feature in approved["visual_features"]))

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

    def test_review_queue_and_approval_gate_generation(self):
        candidate = database.add_dictionary_item({
            "label": "Garden Trowel",
            "category": "Tools",
            "description": "A hand tool with a narrow scoop-shaped blade.",
            "source_note": "Educator submission",
            "features": ["Narrow pointed blade", "Short curved handle", "Small metal neck"]
        })
        self.assertIn(candidate["id"], [item["id"] for item in database.get_review_queue()])
        reviewed = database.save_review_item({
            "item_id": candidate["id"], "action": "approve",
            "label": candidate["label"], "category": candidate["category"],
            "description": candidate["description"], "source_note": candidate["source_note"],
            "features": [
                {"id": candidate["visual_features"][0]["id"], "label": "Narrow pointed blade",
                 "description": "A narrow blade ending in a visible point.", "visual_only": True, "decision": "approved"},
                {"id": candidate["visual_features"][1]["id"], "label": "Short curved handle",
                 "description": "A short handle with a curved outer contour.", "visual_only": True, "decision": "approved"},
                {"id": candidate["visual_features"][2]["id"], "label": "Small metal neck",
                 "description": "A narrow connector between blade and handle.", "visual_only": True, "decision": "rejected"}
            ]
        })
        self.assertTrue(reviewed["approved"])
        self.assertEqual(reviewed["status"], "educator_approved")
        approved = next(item for item in database.get_approved_entries() if item["id"] == candidate["id"])
        self.assertEqual(len(approved["visual_features"]), 2)
        self.assertTrue(all(feature["approved_for_generation"] for feature in approved["visual_features"]))
        self.assertNotIn(candidate["id"], [item["id"] for item in database.get_review_queue()])

    def test_approval_requires_two_or_three_visual_only_features(self):
        candidate = database.add_dictionary_item({
            "label": "Garden Rake", "category": "Tools",
            "description": "A hand tool with a row of teeth.",
            "source_note": "Educator submission",
            "features": ["Row of metal teeth", "Long handle"]
        })
        payload = {
            "item_id": candidate["id"], "action": "approve",
            "label": candidate["label"], "category": candidate["category"],
            "description": candidate["description"], "source_note": candidate["source_note"],
            "features": [
                {"id": f["id"], "label": f["label"], "description": f["description"],
                 "visual_only": True, "decision": "approved"}
                for f in candidate["visual_features"]
            ]
        }
        payload["features"] = payload["features"][:1]
        with self.assertRaisesRegex(ValueError, "every existing feature"):
            database.save_review_item(payload)
        payload["features"] = [{
            "id": f["id"], "label": f["label"], "description": f["description"],
            "visual_only": True, "decision": "approved" if index == 0 else "rejected"
        } for index, f in enumerate(candidate["visual_features"])]
        with self.assertRaisesRegex(ValueError, "two or three"):
            database.save_review_item(payload)
        payload["features"] = [{
            "id": f["id"], "label": f["label"], "description": f["description"],
            "visual_only": False, "decision": "approved"
        } for f in candidate["visual_features"]]
        with self.assertRaisesRegex(ValueError, "visual-only"):
            database.save_review_item(payload)

    def test_rejected_item_is_retained_but_removed_from_review_queue(self):
        candidate = database.add_dictionary_item({
            "label": "Unclear Object", "category": "Other",
            "description": "An object needing identification.",
            "source_note": "Educator submission", "features": ["Unclear shape"]
        })
        rejected = database.save_review_item({"item_id": candidate["id"], "action": "reject"})
        self.assertEqual(rejected["review_status"], "rejected")
        self.assertFalse(rejected["approved"])
        self.assertNotIn(candidate["id"], [item["id"] for item in database.get_review_queue()])

    def test_json_round_trip_does_not_reapprove_rejected_features(self):
        candidate = database.add_dictionary_item({
            "label": "Garden Spade", "category": "Tools",
            "description": "A hand tool with a flat blade.",
            "source_note": "Educator submission",
            "features": ["Flat blade", "Long handle", "D-shaped grip"]
        })
        database.save_review_item({
            "item_id": candidate["id"], "action": "approve",
            "label": candidate["label"], "category": candidate["category"],
            "description": candidate["description"], "source_note": candidate["source_note"],
            "features": [
                {"id": candidate["visual_features"][0]["id"], "label": "Flat blade",
                 "description": "A broad, flat blade with a straight edge.", "visual_only": True, "decision": "approved"},
                {"id": candidate["visual_features"][1]["id"], "label": "Long handle",
                 "description": "A long narrow handle extending from the blade.", "visual_only": True, "decision": "approved"},
                {"id": candidate["visual_features"][2]["id"], "label": "D-shaped grip",
                 "description": "A D-shaped grip at the end of the handle.", "visual_only": True, "decision": "rejected"}
            ]
        })
        exported = next(item for item in database.export_dictionary()["entries"] if item["id"] == candidate["id"])
        self.assertEqual([f["approved_for_generation"] for f in exported["visual_features"]], [True, True, False])
        other_path = self.root / "round-trip.db"
        database.initialize_database(path=other_path)
        with database._connect(other_path) as imported_db:
            database._insert(imported_db, exported, True)
            database._reindex(imported_db)
            restored = database._item(imported_db, candidate["id"])
        eligible = [feature["approved_for_generation"] for feature in restored["visual_features"]]
        self.assertEqual(eligible, [True, True, False])

        for feature in exported["visual_features"]:
            del feature["approved_for_generation"]
        legacy_path = self.root / "legacy-round-trip.db"
        database.initialize_database(path=legacy_path)
        with database._connect(legacy_path) as imported_db:
            database._insert(imported_db, exported, True)
            restored = database._item(imported_db, candidate["id"])
        self.assertEqual([f["approved_for_generation"] for f in restored["visual_features"]], [True, True, False])

    def test_import_preserves_explicit_feature_eligibility(self):
        entry = {
            "id": "test-item", "label": "Test item",
            "visual_features": [
                {"id": "test-enabled", "label": "Enabled"},
                {"id": "test-disabled", "label": "Disabled", "approved_for_generation": False},
                {"id": "test-rejected", "label": "Rejected", "review_status": "rejected",
                 "approved_for_generation": True},
            ]
        }
        with database._connect() as db:
            database._insert(db, entry, True)
            db.execute("UPDATE features SET approved_for_generation=1 WHERE id='test-rejected'")
            restored = database._item(db, entry["id"])
        self.assertEqual([f["approved_for_generation"] for f in restored["visual_features"]], [True, False, False])
        approved = next(item for item in database.get_approved_entries() if item["id"] == entry["id"])
        self.assertEqual([f["id"] for f in approved["visual_features"]], ["test-enabled"])


if __name__ == "__main__":
    unittest.main()
