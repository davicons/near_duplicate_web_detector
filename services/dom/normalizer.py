from django.conf import settings
from bs4 import BeautifulSoup, Comment, NavigableString, Tag

from services.dom.tree import DomNode, serialize_dom


class DomNormalizer:
    def __init__(self, volatile_attrs=None):
        self.volatile_attrs = volatile_attrs if volatile_attrs is not None else settings.VOLATILE_DOM_ATTRIBUTES

    def normalize(self, html):
        soup = BeautifulSoup(html or "", "lxml")
        for tag in soup(["script", "style"]):
            tag.decompose()
        for comment in soup.find_all(string=lambda value: isinstance(value, Comment)):
            comment.extract()

        root = DomNode("document")
        for child in soup.contents:
            converted = self._convert_node(child)
            if converted is not None:
                root.children.append(converted)
        return serialize_dom(root)

    def _convert_node(self, node):
        if isinstance(node, NavigableString):
            text = " ".join(str(node).split())
            if not text:
                return None
            return DomNode("text", text=text)

        if not isinstance(node, Tag):
            return None

        attrs = []
        for name, value in node.attrs.items():
            normalized_name = name.lower()
            if normalized_name in self.volatile_attrs:
                continue
            if isinstance(value, list):
                normalized_value = " ".join(str(item) for item in value)
            else:
                normalized_value = str(value)
            attrs.append((normalized_name, " ".join(normalized_value.split())))

        converted = DomNode(tag=node.name.lower(), attrs=tuple(sorted(attrs)))
        for child in node.contents:
            child_node = self._convert_node(child)
            if child_node is not None:
                converted.children.append(child_node)
        return converted
