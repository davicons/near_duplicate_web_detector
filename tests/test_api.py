from unittest.mock import patch

from django.test import TestCase
from rest_framework.test import APIClient

from apps.comparisons.models import Comparison
from apps.webstates.models import WebState
from services.crawler.capture import CaptureError, CaptureResult
from services.dom.normalizer import DomNormalizer


class ApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.normalizer = DomNormalizer()

    def create_state(self, html, url="https://example.com/page"):
        return WebState.objects.create(
            source_url=url,
            final_url=url,
            title="Example",
            http_status=200,
            raw_html=html,
            normalized_dom=self.normalizer.normalize(html),
            load_time_ms=10,
        )

    def test_invalid_url_returns_400(self):
        response = self.client.post("/api/v1/states/capture/", {"url": "ftp://example.com"}, format="json")

        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.data)
        self.assertEqual(response.data["error"]["code"], "url_rejected")

    def test_private_url_is_rejected(self):
        response = self.client.post("/api/v1/states/capture/", {"url": "http://127.0.0.1"}, format="json")

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data["error"]["code"], "url_rejected")

    @patch("apps.webstates.views.CaptureService.capture")
    def test_inaccessible_page_returns_controlled_error(self, capture):
        capture.side_effect = CaptureError("Page could not be captured.")

        response = self.client.post("/api/v1/states/capture/", {"url": "http://93.184.216.34"}, format="json")

        self.assertEqual(response.status_code, 502)
        self.assertEqual(response.data["error"]["code"], "capture_failed")

    @patch("apps.webstates.views.CaptureService.capture")
    def test_state_capture_persists_state(self, capture):
        capture.return_value = CaptureResult(
            source_url="http://93.184.216.34",
            final_url="http://93.184.216.34",
            title="Example",
            http_status=200,
            html="<html><body><h1>Hello</h1></body></html>",
            screenshot_relative_path="screenshots/example.png",
            load_time_ms=20,
        )

        response = self.client.post("/api/v1/states/capture/", {"url": "http://93.184.216.34"}, format="json")

        self.assertEqual(response.status_code, 201)
        self.assertEqual(WebState.objects.count(), 1)
        self.assertEqual(response.data["title"], "Example")

    def test_state_comparison_persists_comparison(self):
        state_a = self.create_state("<html><body><main><h1>A</h1><button>Add</button></main></body></html>")
        state_b = self.create_state("<html><body><main><h1>B</h1><button>Add</button></main></body></html>", "https://example.com/b")

        response = self.client.post(
            "/api/v1/states/compare/",
            {"state_a_id": state_a.id, "state_b_id": state_b.id, "algorithm": "structural_baseline_v1"},
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(Comparison.objects.count(), 1)
        self.assertEqual(response.data["classification"], "near_duplicate")

    def test_lists_states_and_comparisons(self):
        state_a = self.create_state("<html><body><h1>A</h1></body></html>")
        state_b = self.create_state("<html><body><h1>B</h1></body></html>", "https://example.com/b")
        self.client.post(
            "/api/v1/states/compare/",
            {"state_a_id": state_a.id, "state_b_id": state_b.id, "algorithm": "structural_baseline_v1"},
            format="json",
        )

        states_response = self.client.get("/api/v1/states/")
        comparisons_response = self.client.get("/api/v1/comparisons/")

        self.assertEqual(states_response.status_code, 200)
        self.assertEqual(comparisons_response.status_code, 200)
        self.assertEqual(len(states_response.data), 2)
        self.assertEqual(len(comparisons_response.data), 1)

    def test_openapi_schema_is_available(self):
        response = self.client.get("/api/schema/")

        self.assertEqual(response.status_code, 200)

    def test_root_redirects_to_api_docs(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "/api/docs/")

    def test_missing_state_comparison_returns_uniform_error(self):
        response = self.client.post(
            "/api/v1/states/compare/",
            {"state_a_id": 1, "state_b_id": 2},
            format="json",
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.data["error"]["code"], "state_not_found")
