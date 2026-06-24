import json
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

from django.core.management import call_command
from django.test import SimpleTestCase


class ComparePagesCommandTests(SimpleTestCase):
    def test_compare_pages_tree_kernel_vector_mode_outputs_json(self):
        with TemporaryDirectory() as directory:
            page_a = Path(directory) / "page_a.html"
            page_b = Path(directory) / "page_b.html"
            page_a.write_text("<html><body><main><h1>A</h1></main></body></html>", encoding="utf-8")
            page_b.write_text("<html><body><main><h1>B</h1></main></body></html>", encoding="utf-8")
            output = StringIO()

            call_command("compare_pages", str(page_a), str(page_b), "--mode", "tree_kernel_vector", stdout=output)

            data = json.loads(output.getvalue())
            self.assertEqual(data["version"], "tree_kernel_vector:v2")
            self.assertEqual(len(data["similarity_vector"]), 9)

    def test_compare_pages_structural_baseline_mode_outputs_json(self):
        with TemporaryDirectory() as directory:
            page_a = Path(directory) / "page_a.html"
            page_b = Path(directory) / "page_b.html"
            page_a.write_text("<html><body><main><h1>A</h1></main></body></html>", encoding="utf-8")
            page_b.write_text("<html><body><main><h1>B</h1></main></body></html>", encoding="utf-8")
            output = StringIO()

            call_command("compare_pages", str(page_a), str(page_b), "--mode", "structural_baseline", stdout=output)

            data = json.loads(output.getvalue())
            self.assertEqual(data["version"], "structural_baseline:v1")
            self.assertIn("similarity", data)
