from __future__ import annotations

from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from django.db.models import Q

from detector.models import DatasetSource, KernelFeatureVector, WebPagePair
from detector.services.ml.postgres_importer import _sha256


DEFAULT_USER_AGENT = "near-duplicate-web-detector/0.1"


def hydrate_pair_html_from_metadata_urls(
    source_name: str,
    limit: int | None = None,
    timeout_seconds: int = 15,
    force: bool = False,
    fetcher=None,
) -> dict:
    """Download live HTML for imported dataset pairs that expose state URLs.

    The original dataset files included in this repository store state references
    and sometimes URLs, but not the crawled DOM snapshots. This function is an
    implementation adaptation for local model training, not paper methodology.
    """
    source = DatasetSource.objects.get(name=source_name)
    queryset = WebPagePair.objects.filter(source=source).order_by("id")
    if not force:
        queryset = queryset.filter(Q(html_a="") | Q(html_b=""))
    if limit is not None:
        queryset = queryset[:limit]

    fetch = fetcher or fetch_html
    cache: dict[str, str] = {}
    stats = {
        "source_name": source_name,
        "total_candidates": queryset.count(),
        "total_hydrated": 0,
        "total_skipped": 0,
        "total_errors": 0,
        "method": "live_url_http_fetch",
        "note": "Live URL hydration is an implementation adaptation; the external DB files do not contain original DOM snapshots.",
    }

    for pair in queryset.iterator():
        url_a = str(pair.metadata.get("state_a_url") or "").strip()
        url_b = str(pair.metadata.get("state_b_url") or "").strip()
        if not url_a or not url_b:
            stats["total_skipped"] += 1
            continue

        try:
            html_a = _fetch_cached(url_a, fetch, cache, timeout_seconds)
            html_b = _fetch_cached(url_b, fetch, cache, timeout_seconds)
        except (HTTPError, URLError, TimeoutError, ValueError, OSError):
            stats["total_errors"] += 1
            continue

        pair.html_a = html_a
        pair.html_b = html_b
        pair.html_a_hash = _sha256(html_a)
        pair.html_b_hash = _sha256(html_b)
        pair.metadata = {
            **pair.metadata,
            "html_pending_upload": False,
            "html_hydration_method": "live_url_http_fetch",
        }
        pair.save(update_fields=["html_a", "html_b", "html_a_hash", "html_b_hash", "metadata"])
        KernelFeatureVector.objects.filter(pair=pair).delete()
        stats["total_hydrated"] += 1

    return stats


def fetch_html(url: str, timeout_seconds: int = 15) -> str:
    request = Request(url, headers={"User-Agent": DEFAULT_USER_AGENT})
    with urlopen(request, timeout=timeout_seconds) as response:
        content_type = response.headers.get("Content-Type", "")
        if "html" not in content_type.lower() and content_type:
            raise ValueError(f"URL did not return HTML content: {content_type}")
        raw = response.read()
    html = raw.decode("utf-8", errors="replace")
    if "<" not in html or ">" not in html:
        raise ValueError("Fetched content does not look like HTML.")
    return html


def _fetch_cached(url: str, fetch, cache: dict[str, str], timeout_seconds: int) -> str:
    if url not in cache:
        cache[url] = fetch(url, timeout_seconds=timeout_seconds)
    return cache[url]
