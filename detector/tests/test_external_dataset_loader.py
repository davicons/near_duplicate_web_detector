import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from django.test import SimpleTestCase

from detector.services.ml.external_dataset_loader import ExternalNearDuplicateDatasetLoader


class ExternalDatasetLoaderTests(SimpleTestCase):
    def test_loads_pairs_and_normalizes_labels(self):
        with TemporaryDirectory() as directory:
            db_path = _create_external_db(Path(directory) / "DS.db")
            loader = ExternalNearDuplicateDatasetLoader(str(db_path))

            pairs = list(loader.iter_pairs())

            self.assertEqual(len(pairs), 3)
            self.assertEqual(pairs[1]["label"], "near_duplicate")
            self.assertEqual(pairs[2]["label"], "distinct")

    def test_fails_when_columns_cannot_be_inferred(self):
        with TemporaryDirectory() as directory:
            db_path = Path(directory) / "bad.db"
            with closing(sqlite3.connect(db_path)) as connection:
                connection.execute("CREATE TABLE pairs (left_html TEXT, right_html TEXT, expected TEXT)")
                connection.commit()

            loader = ExternalNearDuplicateDatasetLoader(str(db_path))

            with self.assertRaisesMessage(ValueError, "Unable to infer html_a_column safely"):
                loader.resolve_schema()

    def test_fails_when_resolved_columns_are_state_identifiers_not_html(self):
        with TemporaryDirectory() as directory:
            db_path = Path(directory) / "states.db"
            with closing(sqlite3.connect(db_path)) as connection:
                connection.execute("CREATE TABLE pairs (state1 TEXT, state2 TEXT, label TEXT)")
                connection.execute("INSERT INTO pairs VALUES ('index', 'state2', 'clone')")
                connection.commit()

            loader = ExternalNearDuplicateDatasetLoader(str(db_path))

            with self.assertRaisesMessage(ValueError, "state identifiers, not DOM/HTML"):
                list(loader.iter_pairs())

    def test_can_load_state_references_when_explicitly_allowed(self):
        with TemporaryDirectory() as directory:
            db_path = Path(directory) / "states.db"
            with closing(sqlite3.connect(db_path)) as connection:
                connection.execute(
                    "CREATE TABLE nearduplicates (appname TEXT, crawl TEXT, state1 TEXT, state2 TEXT, HUMAN_CLASSIFICATION INT)"
                )
                connection.execute("CREATE TABLE states (appname TEXT, crawl TEXT, state TEXT, url TEXT)")
                connection.execute("INSERT INTO nearduplicates VALUES ('app', 'crawl0', 'index', 'state2', 0)")
                connection.execute("INSERT INTO states VALUES ('app', 'crawl0', 'index', 'https://example.test/a')")
                connection.execute("INSERT INTO states VALUES ('app', 'crawl0', 'state2', 'https://example.test/b')")
                connection.commit()

            loader = ExternalNearDuplicateDatasetLoader(str(db_path), allow_state_references=True)
            pairs = list(loader.iter_pairs())

            self.assertEqual(len(pairs), 1)
            self.assertEqual(pairs[0]["label"], "clone")
            self.assertEqual(pairs[0]["raw_label"], "0")
            self.assertEqual(pairs[0]["html_a"], "")
            self.assertEqual(pairs[0]["metadata"]["state_a_reference"], "index")
            self.assertEqual(pairs[0]["metadata"]["state_a_url"], "https://example.test/a")
            self.assertEqual(pairs[0]["metadata"]["state_b_url"], "https://example.test/b")
            self.assertTrue(pairs[0]["metadata"]["html_pending_upload"])


def _create_external_db(db_path: Path) -> Path:
    with closing(sqlite3.connect(db_path)) as connection:
        connection.execute("CREATE TABLE pairs (id TEXT, html1 TEXT, html2 TEXT, label TEXT)")
        connection.executemany(
            "INSERT INTO pairs VALUES (?, ?, ?, ?)",
            [
                ("1", "<html><body><main></main></body></html>", "<html><body><main></main></body></html>", "Clone"),
                ("2", "<html><body><main><h1></h1></main></body></html>", "<html><body><main><p></p></main></body></html>", "near-duplicate"),
                ("3", "<html><body><nav></nav></body></html>", "<html><body><table></table></body></html>", "Distinct"),
            ],
        )
        connection.commit()
    return db_path
