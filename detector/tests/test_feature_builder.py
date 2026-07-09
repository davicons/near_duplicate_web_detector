from django.test import TestCase

from detector.models import DatasetSource, KernelFeatureVector, WebPagePair
from detector.services.ml.feature_builder import FEATURE_COLUMNS, build_kernel_features_for_source


class FeatureBuilderTests(TestCase):
    def test_generates_kernel_feature_vector_and_does_not_duplicate(self):
        source = DatasetSource.objects.create(name="DS")
        WebPagePair.objects.create(
            source=source,
            external_id="1",
            html_a="<html><body><main><h1>A</h1></main></body></html>",
            html_b="<html><body><main><h1>B</h1></main></body></html>",
            label="clone",
            html_a_hash="a" * 64,
            html_b_hash="b" * 64,
        )

        first = build_kernel_features_for_source("DS")
        second = build_kernel_features_for_source("DS")

        vector = KernelFeatureVector.objects.get()
        self.assertEqual(first["total_created"], 1)
        self.assertEqual(second["total_created"], 0)
        self.assertEqual(len(vector.vector), 9)
        for column in FEATURE_COLUMNS:
            self.assertGreaterEqual(getattr(vector, column), 0.0)
            self.assertLessEqual(getattr(vector, column), 1.0)

    def test_skips_pairs_without_uploaded_html(self):
        source = DatasetSource.objects.create(name="SS")
        WebPagePair.objects.create(
            source=source,
            external_id="app|crawl|index|state2",
            html_a="",
            html_b="",
            label="near_duplicate",
            html_a_hash="",
            html_b_hash="",
            metadata={"html_pending_upload": True},
        )

        result = build_kernel_features_for_source("SS")

        self.assertEqual(result["total_pairs"], 1)
        self.assertEqual(result["total_pairs_with_html"], 0)
        self.assertEqual(result["total_created"], 0)
        self.assertEqual(KernelFeatureVector.objects.count(), 0)
