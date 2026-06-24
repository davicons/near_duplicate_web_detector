from bs4 import BeautifulSoup, Comment


def normalize_html(html: str) -> str:
    """Return parser-normalized HTML for tree-vector extraction."""
    soup = BeautifulSoup(html or "", "lxml")
    for comment in soup.find_all(string=lambda value: isinstance(value, Comment)):
        comment.extract()
    return str(soup)
