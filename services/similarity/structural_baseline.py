from collections import Counter
from dataclasses import dataclass

from services.dom.tree import DomTreeParser, DomNode


@dataclass(frozen=True)
class SimilarityResult:
    similarity: float
    metrics: dict


class StructuralBaselineSimilarity:
    name = "structural_baseline_v1"
    weights = {
        "tag_frequency": 0.25,
        "node_count": 0.15,
        "max_depth": 0.15,
        "parent_child": 0.25,
        "tag_sequence": 0.20,
    }

    def compare(self, normalized_dom_a, normalized_dom_b):
        features_a = _extract_features(normalized_dom_a)
        features_b = _extract_features(normalized_dom_b)
        scores = {
            "tag_frequency": _counter_similarity(features_a["tag_frequency"], features_b["tag_frequency"]),
            "node_count": _numeric_similarity(features_a["node_count"], features_b["node_count"]),
            "max_depth": _numeric_similarity(features_a["max_depth"], features_b["max_depth"]),
            "parent_child": _counter_similarity(features_a["parent_child"], features_b["parent_child"]),
            "tag_sequence": _sequence_similarity(features_a["tag_sequence"], features_b["tag_sequence"]),
        }
        similarity = sum(scores[name] * self.weights[name] for name in scores)
        if normalized_dom_a != normalized_dom_b and similarity >= 0.95:
            similarity = 0.94
        return SimilarityResult(
            similarity=round(similarity, 6),
            metrics={
                "component_scores": scores,
                "weights": self.weights,
                "features": {
                    "state_a": {
                        "node_count": features_a["node_count"],
                        "max_depth": features_a["max_depth"],
                    },
                    "state_b": {
                        "node_count": features_b["node_count"],
                        "max_depth": features_b["max_depth"],
                    },
                },
                "exact_normalized_dom_match": normalized_dom_a == normalized_dom_b,
                "note": "Structural baseline only; thresholds require calibration with labelled data.",
            },
        )


def _extract_features(normalized_dom):
    parser = DomTreeParser()
    parser.feed(normalized_dom or "")
    parser.close()
    root = parser.root
    tags = []
    parent_child = []

    def walk(node: DomNode, depth):
        tags.append(node.tag)
        max_depth = depth
        for child in node.children:
            parent_child.append((node.tag, child.tag))
            max_depth = max(max_depth, walk(child, depth + 1))
        return max_depth

    max_depth = walk(root, 0)
    return {
        "tag_frequency": Counter(tags),
        "node_count": len(tags),
        "max_depth": max_depth,
        "parent_child": Counter(parent_child),
        "tag_sequence": tags,
    }


def _counter_similarity(counter_a, counter_b):
    keys = set(counter_a) | set(counter_b)
    if not keys:
        return 1.0
    intersection = sum(min(counter_a[key], counter_b[key]) for key in keys)
    union = sum(max(counter_a[key], counter_b[key]) for key in keys)
    return intersection / union if union else 1.0


def _numeric_similarity(value_a, value_b):
    maximum = max(value_a, value_b)
    if maximum == 0:
        return 1.0
    return min(value_a, value_b) / maximum


def _sequence_similarity(sequence_a, sequence_b):
    if not sequence_a and not sequence_b:
        return 1.0
    previous = list(range(len(sequence_b) + 1))
    for index_a, value_a in enumerate(sequence_a, start=1):
        current = [index_a]
        for index_b, value_b in enumerate(sequence_b, start=1):
            cost = 0 if value_a == value_b else 1
            current.append(
                min(
                    previous[index_b] + 1,
                    current[index_b - 1] + 1,
                    previous[index_b - 1] + cost,
                )
            )
        previous = current
    distance = previous[-1]
    maximum = max(len(sequence_a), len(sequence_b))
    return 1 - (distance / maximum)
