from django.test import SimpleTestCase

from detector.services.ml.label_normalizer import normalize_label


class LabelNormalizerTests(SimpleTestCase):
    def test_normalizes_clone(self):
        self.assertEqual(normalize_label("Clone"), "clone")
        self.assertEqual(normalize_label("CLONE"), "clone")

    def test_normalizes_near_duplicate(self):
        self.assertEqual(normalize_label("near-duplicate"), "near_duplicate")
        self.assertEqual(normalize_label("near duplicate"), "near_duplicate")
        self.assertEqual(normalize_label("near_duplicate"), "near_duplicate")

    def test_normalizes_distinct(self):
        self.assertEqual(normalize_label("Distinct"), "distinct")
        self.assertEqual(normalize_label("DISTINCT"), "distinct")

    def test_normalizes_dataset_numeric_labels(self):
        self.assertEqual(normalize_label("0"), "clone")
        self.assertEqual(normalize_label("1"), "near_duplicate")
        self.assertEqual(normalize_label("2"), "distinct")

    def test_unknown_label_raises_value_error(self):
        with self.assertRaises(ValueError):
            normalize_label("unknown")
        with self.assertRaises(ValueError):
            normalize_label("-1")
