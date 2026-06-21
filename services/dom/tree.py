from dataclasses import dataclass, field
from html import escape
from html.parser import HTMLParser


@dataclass
class DomNode:
    tag: str
    attrs: tuple[tuple[str, str], ...] = field(default_factory=tuple)
    children: list["DomNode"] = field(default_factory=list)
    text: str = ""

    def __hash__(self):
        return id(self)

    def __eq__(self, other):
        return self is other


class DomTreeParser(HTMLParser):
    VOID_TAGS = {
        "area",
        "base",
        "br",
        "col",
        "embed",
        "hr",
        "img",
        "input",
        "link",
        "meta",
        "param",
        "source",
        "track",
        "wbr",
    }

    def __init__(self, volatile_attrs=None, remove_tags=None):
        super().__init__(convert_charrefs=True)
        self.volatile_attrs = set(volatile_attrs or [])
        self.remove_tags = set(remove_tags or [])
        self.root = DomNode("document")
        self.stack = [self.root]
        self._ignored_depth = 0

    def handle_starttag(self, tag, attrs):
        tag = tag.lower()
        if self._ignored_depth:
            if tag in self.remove_tags:
                self._ignored_depth += 1
            return
        if tag in self.remove_tags:
            self._ignored_depth = 1
            return

        normalized_attrs = tuple(
            sorted(
                (name.lower(), " ".join((value or "").split()))
                for name, value in attrs
                if name.lower() not in self.volatile_attrs
            )
        )
        node = DomNode(tag=tag, attrs=normalized_attrs)
        self.stack[-1].children.append(node)
        if tag not in self.VOID_TAGS:
            self.stack.append(node)

    def handle_endtag(self, tag):
        tag = tag.lower()
        if self._ignored_depth:
            if tag in self.remove_tags:
                self._ignored_depth -= 1
            return

        for index in range(len(self.stack) - 1, 0, -1):
            if self.stack[index].tag == tag:
                del self.stack[index:]
                return

    def handle_data(self, data):
        if self._ignored_depth:
            return
        text = " ".join(data.split())
        if text:
            current = self.stack[-1]
            current.text = f"{current.text} {text}".strip()

    def handle_comment(self, data):
        return


def serialize_dom(node):
    attrs = "".join(f' {name}="{escape(value, quote=True)}"' for name, value in node.attrs)
    text = escape(node.text, quote=False) if node.text else ""
    children = "".join(serialize_dom(child) for child in node.children)
    return f"<{node.tag}{attrs}>{text}{children}</{node.tag}>"
