from typing import Any

from bs4 import BeautifulSoup, NavigableString, Tag

from detector.services.tree_kernels.tree_node import TreeNode


def dom_to_tree(dom: Any) -> TreeNode:
    """Convert parsed HTML into a simple tag-only tree.

    Text nodes are ignored except for their role in keeping malformed HTML parseable.
    If the input has multiple top-level tags, they are wrapped in a `document` node.
    """
    soup = BeautifulSoup(dom or "", "lxml") if isinstance(dom, str) else dom
    roots = [_convert_tag(child) for child in getattr(soup, "contents", [])]
    roots = [node for node in roots if node is not None]

    if not roots:
        return TreeNode("document")
    if len(roots) == 1:
        return roots[0]
    return TreeNode("document", roots)


def _convert_tag(node: Any) -> TreeNode | None:
    if isinstance(node, NavigableString):
        return None if not str(node).strip() else None
    if not isinstance(node, Tag):
        return None

    tree_node = TreeNode(str(node.name).lower())
    for child in node.contents:
        converted = _convert_tag(child)
        if converted is not None:
            tree_node.add_child(converted)
    return tree_node
