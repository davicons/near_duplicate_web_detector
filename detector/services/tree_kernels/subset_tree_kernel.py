from collections import Counter
from itertools import combinations

from detector.services.tree_kernels.subtree_kernel import _cosine_similarity
from detector.services.tree_kernels.tree_node import TreeNode


def compute_subset_tree_kernel(tree_a: TreeNode, tree_b: TreeNode) -> float:
    """Initial functional approximation of a Subset Tree Kernel.

    It generates incomplete hierarchical fragments that preserve parent-child
    ancestry. The exact recursive SSTK formulation remains future refinement.
    """
    return _cosine_similarity(_subset_fragments(tree_a), _subset_fragments(tree_b))


def _subset_fragments(root: TreeNode) -> Counter[str]:
    fragments: Counter[str] = Counter()

    def visit(node: TreeNode) -> set[str]:
        node_fragments = {node.label}
        child_fragment_sets = [visit(child) for child in node.children]
        direct_child_labels = [child.label for child in node.children]

        for child_fragments in child_fragment_sets:
            for child_fragment in child_fragments:
                node_fragments.add(f"{node.label}({child_fragment})")

        for size in range(1, len(direct_child_labels) + 1):
            for combo in combinations(direct_child_labels, size):
                node_fragments.add(f"{node.label}({','.join(combo)})")

        fragments.update(node_fragments)
        return node_fragments

    visit(root)
    return fragments
