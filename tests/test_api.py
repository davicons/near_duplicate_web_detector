from unittest.mock import patch

from django.test import TestCase, override_settings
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

    @override_settings(DEBUG=True, ALLOW_LOCAL_CAPTURE=True)
    @patch("apps.webstates.views.CaptureService.capture")
    def test_local_url_is_allowed_only_when_enabled_in_debug(self, capture):
        capture.return_value = CaptureResult(
            source_url="http://127.0.0.1:9000/producto_laptop.html",
            final_url="http://127.0.0.1:9000/producto_laptop.html",
            title="Laptop Pro 15",
            http_status=200,
            html="<html><body><main><h1>Laptop Pro 15</h1></main></body></html>",
            screenshot_relative_path="screenshots/local.png",
            load_time_ms=15,
        )

        response = self.client.post(
            "/api/v1/states/capture/",
            {"url": "http://127.0.0.1:9000/producto_laptop.html"},
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(WebState.objects.count(), 1)

    @override_settings(DEBUG=False, ALLOW_LOCAL_CAPTURE=True)
    def test_local_url_remains_blocked_when_debug_is_false(self):
        response = self.client.post(
            "/api/v1/states/capture/",
            {"url": "http://localhost:9000/producto_laptop.html"},
            format="json",
        )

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

    def test_state_comparison_defaults_to_structural_baseline(self):
        state_a = self.create_state("<html><body><main><h1>A</h1></main></body></html>")
        state_b = self.create_state("<html><body><main><h1>A</h1></main></body></html>", "https://example.com/b")

        response = self.client.post(
            "/api/v1/states/compare/",
            {"state_a_id": state_a.id, "state_b_id": state_b.id},
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["algorithm"], "structural_baseline_v1")

    @patch("apps.comparisons.views.CaptureService.capture")
    def test_url_comparison_captures_states_and_returns_comparison_information(self, capture):
        def capture_url(url):
            title = "Laptop" if url.endswith("/laptop") else "Phone"
            return CaptureResult(
                source_url=url,
                final_url=url,
                title=title,
                http_status=200,
                html=f"<html><body><main><h1>{title}</h1><button>Add</button></main></body></html>",
                screenshot_relative_path=f"screenshots/{title.lower()}.png",
                load_time_ms=25,
            )

        capture.side_effect = capture_url

        response = self.client.post(
            "/api/v1/urls/compare/",
            {
                "url_a": "http://93.184.216.34/laptop",
                "url_b": "http://93.184.216.34/phone",
            },
            format="json",
        )

        comparison = Comparison.objects.get()
        state_a = WebState.objects.get(source_url="http://93.184.216.34/laptop")
        state_b = WebState.objects.get(source_url="http://93.184.216.34/phone")

        self.assertEqual(response.status_code, 201)
        self.assertEqual(WebState.objects.count(), 2)
        self.assertEqual(response.data["state_a"], state_a.id)
        self.assertEqual(response.data["state_b"], state_b.id)
        self.assertEqual(response.data["classification"], "near_duplicate")
        self.assertEqual(response.data["algorithm"], "structural_baseline_v1")
        self.assertEqual(response.data["metrics"], comparison.metrics)
        self.assertIn("component_scores", response.data["metrics"])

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
