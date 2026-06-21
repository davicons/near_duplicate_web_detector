from dataclasses import dataclass
from functools import lru_cache

from services.dom.tree import DomNode
from services.dom.tree_utils import (
    get_children,
    get_tag,
    is_preterminal,
    list_nodes,
    parse_normalized_dom,
)


@dataclass(frozen=True)
class SimilarityResult:
    similarity: float
    metrics: dict


def _build_kernel_metrics(kernel_name, lambda_, total, positive_pairs, total_pairs, nodes_a, nodes_b, details, **extra):
    base = {
        "kernel": kernel_name,
        "lambda": lambda_,
        "total_kernel_value": round(total, 6),
        "positive_pairs": positive_pairs,
        "total_pairs": total_pairs,
        "nodes_a": nodes_a,
        "nodes_b": nodes_b,
        "sample_details": details,
    }
    base.update(extra)
    return base


def _compute_kernel(root_a, root_b, delta_fn):
    nodes_a = list_nodes(root_a)
    nodes_b = list_nodes(root_b)
    total = 0.0
    pair_count = 0
    details = []
    for na in nodes_a:
        for nb in nodes_b:
            d = delta_fn(na, nb)
            total += d
            if d > 0:
                pair_count += 1
                if len(details) < 10:
                    details.append({"node_a": na.tag, "node_b": nb.tag, "delta": round(d, 6)})
    return total, pair_count, len(nodes_a), len(nodes_b), details


def _make_stk_delta(lambda_):
    @lru_cache(maxsize=None)
    def delta(n1: DomNode, n2: DomNode) -> float:
        if get_tag(n1) != get_tag(n2):
            return 0.0
        if is_preterminal(n1) and is_preterminal(n2):
            return lambda_
        ch1 = get_children(n1)
        ch2 = get_children(n2)
        if len(ch1) != len(ch2):
            return 0.0
        prod = lambda_
        for c1, c2 in zip(ch1, ch2):
            prod *= 1.0 + delta(c1, c2)
        return prod
    return delta


class SubtreeKernel:
    name = "tree_kernel_stk_v1"

    def __init__(self, lambda_: float = 0.4):
        self.lambda_ = lambda_

    def compute(self, dom_a: str, dom_b: str) -> SimilarityResult:
        root_a = parse_normalized_dom(dom_a)
        root_b = parse_normalized_dom(dom_b)
        delta_fn = _make_stk_delta(self.lambda_)
        total, pair_count, na, nb, details = _compute_kernel(root_a, root_b, delta_fn)
        return SimilarityResult(
            similarity=round(total, 6),
            metrics=_build_kernel_metrics("STK", self.lambda_, total, pair_count, pair_count * pair_count, na, nb, details),
        )


class SubsetTreeKernel:
    name = "tree_kernel_sstk_v1"

    def __init__(self, lambda_: float = 0.4):
        self.lambda_ = lambda_

    def compute(self, dom_a: str, dom_b: str) -> SimilarityResult:
        root_a = parse_normalized_dom(dom_a)
        root_b = parse_normalized_dom(dom_b)
        delta_fn = _make_stk_delta(self.lambda_)
        total, pair_count, na, nb, details = _compute_kernel(root_a, root_b, delta_fn)
        return SimilarityResult(
            similarity=round(total, 6),
            metrics=_build_kernel_metrics("SSTK", self.lambda_, total, pair_count, pair_count * pair_count, na, nb, details),
        )

    def compare(self, dom_a: str, dom_b: str) -> SimilarityResult:
        return self.compute(dom_a, dom_b)


def _make_ptk_delta(lambda_, mu):
    @lru_cache(maxsize=None)
    def delta(n1: DomNode, n2: DomNode) -> float:
        if get_tag(n1) != get_tag(n2):
            return 0.0
        ch1 = get_children(n1)
        ch2 = get_children(n2)
        if not ch1 and not ch2:
            return lambda_ * (mu ** 2)
        m, n = len(ch1), len(ch2)
        if m == 0 or n == 0:
            return 0.0
        dp = [[0.0] * (n + 1) for _ in range(m + 1)]
        ss = [[0.0] * (n + 1) for _ in range(m + 1)]
        for i in range(1, m + 1):
            for j in range(1, n + 1):
                child_kernel = delta(ch1[i - 1], ch2[j - 1])
                dp[i][j] = dp[i - 1][j - 1] * mu + child_kernel
                ss[i][j] = ss[i - 1][j] + ss[i][j - 1] - ss[i - 1][j - 1] + dp[i][j]
        return lambda_ * ss[m][n]
    return delta


class PartialTreeKernel:
    name = "tree_kernel_ptk_v1"

    def __init__(self, lambda_: float = 0.4, mu: float = 0.4):
        self.lambda_ = lambda_
        self.mu = mu

    def compute(self, dom_a: str, dom_b: str) -> SimilarityResult:
        root_a = parse_normalized_dom(dom_a)
        root_b = parse_normalized_dom(dom_b)
        delta_fn = _make_ptk_delta(self.lambda_, self.mu)
        total, pair_count, na, nb, details = _compute_kernel(root_a, root_b, delta_fn)
        return SimilarityResult(
            similarity=round(total, 6),
            metrics=_build_kernel_metrics(
                "PTK", self.lambda_, total, pair_count, pair_count * pair_count, na, nb, details,
                mu=self.mu,
            ),
        )

    def compare(self, dom_a: str, dom_b: str) -> SimilarityResult:
        return self.compute(dom_a, dom_b)
