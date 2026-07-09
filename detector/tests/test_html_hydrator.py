from django.test import TestCase

from detector.models import DatasetSource, WebPagePair
from detector.services.ml.html_hydrator import hydrate_pair_html_from_metadata_urls


class HtmlHydratorTests(TestCase):
    def test_hydrates_pair_html_from_metadata_urls(self):
        source = DatasetSource.objects.create(name="DS")
        pair = WebPagePair.objects.create(
            source=source,
            external_id="app|crawl|index|state2",
            label="near_duplicate",
            metadata={
                "html_pending_upload": True,
                "state_a_url": "https://example.test/a",
                "state_b_url": "https://example.test/b",
            },
        )

        result = hydrate_pair_html_from_metadata_urls("DS", fetcher=_fake_fetch_html)

        pair.refresh_from_db()
        self.assertEqual(result["total_hydrated"], 1)
        self.assertIn("<main>A</main>", pair.html_a)
        self.assertIn("<main>B</main>", pair.html_b)
        self.assertEqual(len(pair.html_a_hash), 64)
        self.assertFalse(pair.metadata["html_pending_upload"])
        self.assertEqual(pair.metadata["html_hydration_method"], "live_url_http_fetch")

    def test_skips_pairs_without_state_urls(self):
        source = DatasetSource.objects.create(name="SS")
        WebPagePair.objects.create(
            source=source,
            external_id="app|crawl|index|state2",
            label="distinct",
            metadata={"html_pending_upload": True},
        )

        result = hydrate_pair_html_from_metadata_urls("SS", fetcher=_fake_fetch_html)

        self.assertEqual(result["total_skipped"], 1)
        self.assertEqual(WebPagePair.objects.get().html_a, "")


def _fake_fetch_html(url: str, timeout_seconds: int = 15) -> str:
    pages = {
        "https://example.test/a": "<html><body><main>A</main></body></html>",
        "https://example.test/b": "<html><body><main>B</main></body></html>",
    }
    return pages[url]
