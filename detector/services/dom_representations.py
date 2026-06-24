from bs4 import BeautifulSoup

from detector.services.dom_normalizer import normalize_html


REPRESENTATION_NAMES = ("as_is", "only_body", "only_body_no_scripts")
REMOVABLE_BODY_TAGS = ("script", "style", "noscript")


def build_dom_representations(html: str) -> dict[str, str]:
    normalized = normalize_html(html)
    return {
        "as_is": _as_is(normalized),
        "only_body": _only_body(normalized, remove_scripts=False),
        "only_body_no_scripts": _only_body(normalized, remove_scripts=True),
    }


def _as_is(html: str) -> str:
    return str(BeautifulSoup(html or "", "lxml"))


def _only_body(html: str, remove_scripts: bool) -> str:
    soup = BeautifulSoup(html or "", "lxml")
    body = soup.body
    if body is None:
        body = soup.new_tag("body")
        for child in list(soup.contents):
            body.append(child.extract())

    if remove_scripts:
        for tag in body.find_all(REMOVABLE_BODY_TAGS):
            tag.decompose()

    return str(body)
