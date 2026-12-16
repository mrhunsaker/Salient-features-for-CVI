import tempfile
import unittest
from pathlib import Path

from salient_app.database import _connect, _reindex, _insert, initialize_database


class DictionaryNormalizationTests(unittest.TestCase):
    def test_existing_sqlite_text_is_lowercased_and_aliases_are_deduplicated(self):
        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / "dictionary.sqlite3"
            initialize_database(path=database)
            with _connect(database) as db:
                now = "2026-01-01T00:00:00+00:00"
                db.execute(
                    "INSERT INTO objects(id,label,category,description,created_at,updated_at) VALUES(?,?,?,?,?,?)",
                    ("test-object", "Mixed Case Object", "Household Items", "A Mixed Case Description", now, now),
                )
                db.execute(
                    "INSERT INTO features(id,object_id,label,description,review_status,source_text) VALUES(?,?,?,?,?,?)",
                    ("test-feature", "test-object", "Curved Handle", "A Curved Handle", "Approved", "Curved Handle"),
                )
                db.execute("INSERT INTO aliases(object_id,alias) VALUES(?,?)", ("test-object", "Cup"))
                db.execute("INSERT INTO aliases(object_id,alias) VALUES(?,?)", ("test-object", "cup"))
                _reindex(db)
                db.execute("INSERT OR REPLACE INTO metadata VALUES('schema_version','1')")

            initialize_database(path=database)

            with _connect(database) as db:
                item = db.execute("SELECT label,category,description FROM objects WHERE id='test-object'").fetchone()
                feature = db.execute("SELECT label,description,review_status,source_text FROM features WHERE id='test-feature'").fetchone()
                aliases = [row[0] for row in db.execute("SELECT alias FROM aliases WHERE object_id='test-object'")]
                self.assertEqual(tuple(item), ("mixed case object", "household items", "a mixed case description"))
                self.assertEqual(tuple(feature), ("curved handle", "a curved handle", "approved", "curved handle"))
                self.assertEqual(aliases, ["cup"])
                indexed = db.execute("SELECT label,aliases FROM dictionary_fts WHERE object_id='test-object'").fetchone()
                self.assertEqual(indexed["label"], "mixed case object")
                self.assertEqual(indexed["aliases"], "cup")

    def test_seed_import_lowercases_display_text(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            seed = root / "seed.json"
            seed.write_text(
                '{"entries":[{"id":"mixed-object","label":"Mixed Object","category":"Home",'
                '"description":"A Useful Object","visual_features":[{"id":"feature-one",'
                '"label":"Round Top","description":"A Round Top","visual_only":true}]}]}',
                encoding="utf-8",
            )
            database = root / "dictionary.sqlite3"
            initialize_database(seed, database)
            with _connect(database) as db:
                item = db.execute("SELECT label,category,description FROM objects WHERE id='mixed-object'").fetchone()
                feature = db.execute("SELECT label,description FROM features WHERE id='feature-one'").fetchone()
                self.assertEqual(tuple(item), ("mixed object", "home", "a useful object"))
                self.assertEqual(tuple(feature), ("round top", "a round top"))

    def test_approved_seed_promotes_existing_imported_candidate_in_place(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            seed = root / "seed.json"
            database = root / "dictionary.sqlite3"
            candidate = {
                "candidate_entries": [{
                    "id": "candidate-cup",
                    "label": "cup",
                    "status": "source_dictionary_candidate",
                    "review_status": "needs_educator_review",
                    "source": "user_supplied_cvi_salient_features_dictionary",
                    "candidate_features": [{
                        "id": "cup-feature-01",
                        "label": "handle",
                        "source_text": "handle",
                        "visual_only": None,
                        "review_status": "unreviewed"
                    }]
                }, {
                    "id": "candidate-cup-duplicate",
                    "label": "cup",
                    "status": "source_dictionary_candidate",
                    "review_status": "needs_educator_review",
                    "candidate_features": []
                }]
            }
            seed.write_text(__import__("json").dumps(candidate), encoding="utf-8")
            initialize_database(seed, database)

            approved = {
                "entries": [{
                    "id": "candidate-cup",
                    "label": "cup",
                    "category": "food and drink",
                    "description": "a food and drink item with a visible handle.",
                    "status": "approved_user_import",
                    "review_status": "approved",
                    "source_dataset": "user_supplied_cvi_salient_features_dictionary",
                    "source_note": "owner-supplied dictionary.md import.",
                    "visual_features": [{
                        "id": "cup-feature-01",
                        "label": "handle",
                        "description": "a visible handle attached to the cup.",
                        "visual_only": True,
                        "review_status": "approved",
                        "source_text": "handle"
                    }]
                }]
            }
            seed.write_text(__import__("json").dumps(approved), encoding="utf-8")
            initialize_database(seed, database)

            with _connect(database) as db:
                objects = db.execute("SELECT id,label,category,is_approved,review_status,source_dataset FROM objects").fetchall()
                feature = db.execute("SELECT label,visual_only,review_status,approved_for_generation FROM features").fetchone()
                self.assertEqual(len(objects), 1)
                self.assertEqual(tuple(objects[0]), (
                    "candidate-cup", "cup", "food and drink", 1, "approved",
                    "user_supplied_cvi_salient_features_dictionary"
                ))
                self.assertEqual(tuple(feature), ("handle", 1, "approved", 1))


if __name__ == "__main__":
    unittest.main()
