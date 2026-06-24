from collections import Counter

from detector.services.tree_kernels.tree_node import TreeNode


def compute_subtree_kernel(tree_a: TreeNode, tree_b: TreeNode) -> float:
    """Initial functional approximation of a Subtree Kernel.

    It compares complete subtree signatures with frequency-based cosine similarity.
    This is an engineering baseline inspired by STK, not a full paper reproduction.
    """
    return _cosine_similarity(_subtree_signatures(tree_a), _subtree_signatures(tree_b))


def _subtree_signatures(root: TreeNode) -> Counter[str]:
    signatures: Counter[str] = Counter()

    def visit(node: TreeNode) -> str:
        child_signatures = [visit(child) for child in node.children]
        signature = node.label if not child_signatures else f"{node.label}({','.join(child_signatures)})"
        signatures[signature] += 1
        return signature

    visit(root)
    return signatures


def _cosine_similarity(counter_a: Counter[str], counter_b: Counter[str]) -> float:
    if not counter_a and not counter_b:
        return 1.0
    if not counter_a or not counter_b:
        return 0.0
    keys = set(counter_a) | set(counter_b)
    dot = sum(counter_a[key] * counter_b[key] for key in keys)
    norm_a = sum(value * value for value in counter_a.values()) ** 0.5
    norm_b = sum(value * value for value in counter_b.values()) ** 0.5
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return round(max(0.0, min(1.0, dot / (norm_a * norm_b))), 6)
