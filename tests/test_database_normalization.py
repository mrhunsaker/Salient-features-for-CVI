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


if __name__ == "__main__":
    unittest.main()
