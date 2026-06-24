from collections import defaultdict
from itertools import combinations

from detector.services.tree_kernels.tree_node import TreeNode


def compute_partial_tree_kernel(
    tree_a: TreeNode,
    tree_b: TreeNode,
    max_depth: int = 5,
    max_fragments: int = 5000,
    decay_factor: float = 0.8,
) -> float:
    """Initial functional approximation of a Partial Tree Kernel.

    It permits flexible child subsequences and caps generated fragments to avoid
    combinatorial explosion. The parameters are implementation safeguards.
    """
    fragments_a = _partial_fragments(tree_a, max_depth, max_fragments, decay_factor)
    fragments_b = _partial_fragments(tree_b, max_depth, max_fragments, decay_factor)
    return _weighted_cosine_similarity(fragments_a, fragments_b)


def _partial_fragments(
    root: TreeNode,
    max_depth: int,
    max_fragments: int,
    decay_factor: float,
) -> dict[str, float]:
    fragments: dict[str, float] = defaultdict(float)

    def add(signature: str, weight: float) -> None:
        if len(fragments) < max_fragments or signature in fragments:
            fragments[signature] += weight

    def visit(node: TreeNode, depth: int) -> list[str]:
        if depth > max_depth or len(fragments) >= max_fragments:
            return []

        weight = decay_factor ** max(depth - 1, 0)
        local = [node.label]
        add(node.label, weight)

        child_signatures: list[str] = []
        for child in node.children:
            child_signatures.extend(visit(child, depth + 1)[:20])
            if len(fragments) >= max_fragments:
                break

        max_combo_size = min(len(child_signatures), 4)
        for size in range(1, max_combo_size + 1):
            for combo in combinations(child_signatures, size):
                signature = f"{node.label}({','.join(combo)})"
                add(signature, weight * decay_factor)
                local.append(signature)
                if len(fragments) >= max_fragments:
                    return local
        return local

    visit(root, 1)
    return dict(fragments)


def _weighted_cosine_similarity(values_a: dict[str, float], values_b: dict[str, float]) -> float:
    if not values_a and not values_b:
        return 1.0
    if not values_a or not values_b:
        return 0.0
    keys = set(values_a) | set(values_b)
    dot = sum(values_a.get(key, 0.0) * values_b.get(key, 0.0) for key in keys)
    norm_a = sum(value * value for value in values_a.values()) ** 0.5
    norm_b = sum(value * value for value in values_b.values()) ** 0.5
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return round(max(0.0, min(1.0, dot / (norm_a * norm_b))), 6)
