from services.dom.tree import DomNode, DomTreeParser


def parse_normalized_dom(normalized_dom: str) -> DomNode:
    parser = DomTreeParser()
    parser.feed(normalized_dom or "")
    parser.close()
    return parser.root


def get_children(node: DomNode) -> list[DomNode]:
    return node.children


def get_tag(node: DomNode) -> str:
    return node.tag


def is_preterminal(node: DomNode) -> bool:
    if not node.children:
        return True
    return all(not c.children for c in node.children)


def node_label(node: DomNode) -> str:
    return node.tag


def list_nodes(root: DomNode) -> list[DomNode]:
    result = []

    def walk(n: DomNode):
        result.append(n)
        for c in n.children:
            walk(c)

    walk(root)
    return result


def production(node: DomNode) -> tuple:
    return (node.tag, tuple(c.tag for c in node.children))
