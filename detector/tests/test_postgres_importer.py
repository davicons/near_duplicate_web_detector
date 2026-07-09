import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from django.test import TestCase

from detector.models import DatasetSource, WebPagePair
from detector.services.ml.postgres_importer import import_near_duplicate_dataset_to_postgres


class PostgresImporterTests(TestCase):
    def test_imports_pairs_calculates_hashes_and_avoids_duplicates(self):
        with TemporaryDirectory() as directory:
            db_path = _create_import_db(Path(directory) / "DS.db")

            first = import_near_duplicate_dataset_to_postgres(str(db_path), "DS")
            second = import_near_duplicate_dataset_to_postgres(str(db_path), "DS")

            source = DatasetSource.objects.get(name="DS")
            pair = WebPagePair.objects.get(external_id="1")
            self.assertEqual(first["total_created"], 2)
            self.assertEqual(second["total_created"], 0)
            self.assertEqual(second["total_skipped"], 2)
            self.assertEqual(source.total_pairs, 2)
            self.assertEqual(len(pair.html_a_hash), 64)
            self.assertEqual(len(pair.html_b_hash), 64)

    def test_imports_dataset_references_with_pending_html(self):
        with TemporaryDirectory() as directory:
            db_path = Path(directory) / "SS.db"
            with closing(sqlite3.connect(db_path)) as connection:
                connection.execute(
                    "CREATE TABLE nearduplicates (appname TEXT, crawl TEXT, state1 TEXT, state2 TEXT, HUMAN_CLASSIFICATION INT)"
                )
                connection.execute("INSERT INTO nearduplicates VALUES ('app', 'crawl0', 'index', 'state2', 2)")
                connection.commit()

            result = import_near_duplicate_dataset_to_postgres(str(db_path), "SS")
            pair = WebPagePair.objects.get(source__name="SS")

            self.assertEqual(result["total_created"], 1)
            self.assertEqual(pair.label, "distinct")
            self.assertEqual(pair.html_a, "")
            self.assertEqual(pair.html_b, "")
            self.assertTrue(pair.metadata["html_pending_upload"])


def _create_import_db(db_path: Path) -> Path:
    with closing(sqlite3.connect(db_path)) as connection:
        connection.execute("CREATE TABLE pairs (id TEXT, html_a TEXT, html_b TEXT, label TEXT)")
        connection.executemany(
            "INSERT INTO pairs VALUES (?, ?, ?, ?)",
            [
                ("1", "<html><body><main></main></body></html>", "<html><body><main></main></body></html>", "clone"),
                ("2", "<html><body><main><h1></h1></main></body></html>", "<html><body><main><p></p></main></body></html>", "near duplicate"),
            ],
        )
        connection.commit()
    return db_path
