from django.test import SimpleTestCase, override_settings

from services.classification.thresholds import ThresholdClassifier
from services.dom.normalizer import DomNormalizer
from services.similarity.structural_baseline import StructuralBaselineSimilarity


@override_settings(BASELINE_CLONE_THRESHOLD=0.95, BASELINE_NEAR_DUPLICATE_THRESHOLD=0.75)
class StructuralBaselineCompatibilityTests(SimpleTestCase):
    def test_existing_structural_baseline_still_classifies_clone(self):
        normalizer = DomNormalizer()
        dom_a = normalizer.normalize("<html><body><main><h1>A</h1></main></body></html>")
        dom_b = normalizer.normalize("<html><body><main><h1>A</h1></main></body></html>")

        result = StructuralBaselineSimilarity().compare(dom_a, dom_b)
        classification = ThresholdClassifier().classify(result.similarity)

        self.assertEqual(result.similarity, 1.0)
        self.assertEqual(classification, "clone")
