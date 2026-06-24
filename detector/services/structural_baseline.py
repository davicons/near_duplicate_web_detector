from services.dom.normalizer import DomNormalizer
from services.similarity.structural_baseline import StructuralBaselineSimilarity


def compare_structural_baseline(html_a: str, html_b: str) -> dict:
    normalizer = DomNormalizer()
    result = StructuralBaselineSimilarity().compare(
        normalizer.normalize(html_a),
        normalizer.normalize(html_b),
    )
    return {
        "version": "structural_baseline:v1",
        "similarity": result.similarity,
        "metrics": result.metrics,
    }
