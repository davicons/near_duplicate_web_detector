from detector.services.dom_representations import REPRESENTATION_NAMES, build_dom_representations
from detector.services.tree_kernels.dom_to_tree import dom_to_tree
from detector.services.tree_kernels.partial_tree_kernel import compute_partial_tree_kernel
from detector.services.tree_kernels.subset_tree_kernel import compute_subset_tree_kernel
from detector.services.tree_kernels.subtree_kernel import compute_subtree_kernel
from detector.services.tree_kernels.tree_node import TreeNode


VECTOR_VERSION = "tree_kernel_vector:v2"
MAX_TREE_NODES = 400
MAX_TREE_DEPTH = 8
MAX_CHILDREN_PER_NODE = 8
KERNELS = (
    ("subtree_kernel", compute_subtree_kernel),
    ("subset_tree_kernel", compute_subset_tree_kernel),
    ("partial_tree_kernel", compute_partial_tree_kernel),
)


def compute_tree_kernel_vector(html_a: str, html_b: str) -> dict:
    representations_a = build_dom_representations(html_a)
    representations_b = build_dom_representations(html_b)
    similarity_vector: dict[str, float] = {}

    for representation_name in REPRESENTATION_NAMES:
        tree_a = _bounded_tree(dom_to_tree(representations_a[representation_name]))
        tree_b = _bounded_tree(dom_to_tree(representations_b[representation_name]))
        for kernel_name, kernel_fn in KERNELS:
            key = f"{representation_name}_{kernel_name}"
            similarity_vector[key] = kernel_fn(tree_a, tree_b)

    return {
        "version": VECTOR_VERSION,
        "similarity_vector": similarity_vector,
        "implementation_limits": {
            "max_tree_nodes": MAX_TREE_NODES,
            "max_tree_depth": MAX_TREE_DEPTH,
            "max_children_per_node": MAX_CHILDREN_PER_NODE,
            "note": "Engineering safeguards for local execution; not paper parameters.",
        },
    }


def _bounded_tree(
    root: TreeNode,
    max_nodes: int = MAX_TREE_NODES,
    max_depth: int = MAX_TREE_DEPTH,
    max_children_per_node: int = MAX_CHILDREN_PER_NODE,
) -> TreeNode:
    node_count = 0

    def clone(node: TreeNode, depth: int) -> TreeNode | None:
        nonlocal node_count
        if node_count >= max_nodes:
            return None
        node_count += 1
        bounded = TreeNode(node.label)
        if depth >= max_depth:
            return bounded
        for child in node.children[:max_children_per_node]:
            bounded_child = clone(child, depth + 1)
            if bounded_child is not None:
                bounded.add_child(bounded_child)
            if node_count >= max_nodes:
                break
        return bounded

    return clone(root, 1) or TreeNode(root.label)
