from services.similarity.tree_kernels import (
    PartialTreeKernel,
    SimilarityResult,
    SubsetTreeKernel,
    SubtreeKernel,
)


def _cosine_normalize(raw_value, self_value, other_value):
    denominator = (self_value * other_value) ** 0.5
    if denominator == 0.0:
        return 0.0
    return raw_value / denominator


class CombinedTreeKernel:
    name = "tree_kernel_combined_v1"

    def __init__(self, weights: dict | None = None, lambda_: float = 0.4, mu: float = 0.4):
        self.weights = weights if weights is not None else {"stk": 0.33, "sstk": 0.33, "ptk": 0.34}
        self.lambda_ = lambda_
        self.mu = mu
        self._stk = SubtreeKernel(lambda_=lambda_)
        self._sstk = SubsetTreeKernel(lambda_=lambda_)
        self._ptk = PartialTreeKernel(lambda_=lambda_, mu=mu)

    def compare(self, dom_a: str, dom_b: str) -> SimilarityResult:
        stk_result = self._stk.compute(dom_a, dom_b)
        sstk_result = self._sstk.compute(dom_a, dom_b)
        ptk_result = self._ptk.compute(dom_a, dom_b)
        stk_self = self._stk.compute(dom_a, dom_a).similarity
        sstk_self = self._sstk.compute(dom_a, dom_a).similarity
        ptk_self = self._ptk.compute(dom_a, dom_a).similarity
        stk_other = self._stk.compute(dom_b, dom_b).similarity
        sstk_other = self._sstk.compute(dom_b, dom_b).similarity
        ptk_other = self._ptk.compute(dom_b, dom_b).similarity

        raw_scores = {
            "stk": stk_result.similarity,
            "sstk": sstk_result.similarity,
            "ptk": ptk_result.similarity,
        }
        normalized_scores = {
            "stk": _cosine_normalize(raw_scores["stk"], stk_self, stk_other),
            "sstk": _cosine_normalize(raw_scores["sstk"], sstk_self, sstk_other),
            "ptk": _cosine_normalize(raw_scores["ptk"], ptk_self, ptk_other),
        }
        combined = sum(normalized_scores[k] * self.weights[k] for k in self.weights)
        return SimilarityResult(
            similarity=round(combined, 6),
            metrics={
                "kernel": "CombinedTK",
                "weights": self.weights,
                "lambda": self.lambda_,
                "mu": self.mu,
                "raw_kernel_values": raw_scores,
                "normalized_kernel_values": normalized_scores,
                "self_kernel_a": {"stk": stk_self, "sstk": sstk_self, "ptk": ptk_self},
                "self_kernel_b": {"stk": stk_other, "sstk": sstk_other, "ptk": ptk_other},
                "individual_metrics": {
                    "stk": {k: v for k, v in stk_result.metrics.items() if k != "sample_details"},
                    "sstk": {k: v for k, v in sstk_result.metrics.items() if k != "sample_details"},
                    "ptk": {k: v for k, v in ptk_result.metrics.items() if k != "sample_details"},
                },
                "normalization": "cosine",
                "note": "Cosine normalization is an engineering decision to map kernel values to [0,1] for threshold classification. The original paper uses raw kernel values as SVM features, not as direct similarity scores.",
            },
        )
