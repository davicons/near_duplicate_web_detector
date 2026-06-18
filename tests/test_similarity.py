from django.test import SimpleTestCase, override_settings

from services.classification.thresholds import ThresholdClassifier
from services.dom.normalizer import DomNormalizer
from services.similarity.structural_baseline import StructuralBaselineSimilarity


@override_settings(BASELINE_CLONE_THRESHOLD=0.95, BASELINE_NEAR_DUPLICATE_THRESHOLD=0.75)
class StructuralBaselineTests(SimpleTestCase):
    def setUp(self):
        self.normalizer = DomNormalizer()
        self.similarity = StructuralBaselineSimilarity()
        self.classifier = ThresholdClassifier()

    def classify(self, html_a, html_b):
        normalized_a = self.normalizer.normalize(html_a)
        normalized_b = self.normalizer.normalize(html_b)
        result = self.similarity.compare(normalized_a, normalized_b)
        return self.classifier.classify(result.similarity), result

    def test_identical_doms_are_clone(self):
        classification, result = self.classify(
            "<html><body><main><h1>Book</h1><button>Add</button></main></body></html>",
            "<html><body><main><h1>Book</h1><button>Add</button></main></body></html>",
        )

        self.assertEqual(classification, "clone")
        self.assertEqual(result.similarity, 1.0)

    def test_same_template_different_text_is_near_duplicate(self):
        classification, result = self.classify(
            "<html><body><main><h1>Clean Code</h1><p>Robert Martin</p><button>Add</button></main></body></html>",
            "<html><body><main><h1>Refactoring</h1><p>Martin Fowler</p><button>Add</button></main></body></html>",
        )

        self.assertEqual(classification, "near_duplicate")
        self.assertGreaterEqual(result.similarity, 0.75)
        self.assertLess(result.similarity, 0.95)

    def test_different_structures_are_distinct(self):
        classification, result = self.classify(
            "<html><body><main><article><h1>Book</h1><button>Add</button></article></main></body></html>",
            "<html><body><nav><ul><li>A</li><li>B</li></ul></nav><footer>Legal</footer></body></html>",
        )

        self.assertEqual(classification, "distinct")
        self.assertLess(result.similarity, 0.75)
