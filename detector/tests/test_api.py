from django.test import TestCase
from rest_framework.test import APIClient


class DetectorApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_tree_kernel_vector_endpoint_returns_vector(self):
        response = self.client.post(
            "/api/detector/tree-kernel-vector/",
            {
                "html_a": "<html><body><main><h1>A</h1></main></body></html>",
                "html_b": "<html><body><main><h1>B</h1></main></body></html>",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["version"], "tree_kernel_vector:v2")
        self.assertEqual(len(response.data["similarity_vector"]), 9)

    def test_tree_kernel_vector_endpoint_rejects_missing_html(self):
        response = self.client.post(
            "/api/detector/tree-kernel-vector/",
            {"html_a": "<html></html>"},
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("html_b", response.data["error"])

    def test_tree_kernel_vector_endpoint_rejects_empty_html(self):
        response = self.client.post(
            "/api/detector/tree-kernel-vector/",
            {"html_a": "", "html_b": "<html></html>"},
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("html_a", response.data["error"])
