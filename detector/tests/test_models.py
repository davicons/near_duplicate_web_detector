from django.test import TestCase

from detector.models import DatasetSource, KernelFeatureVector, SVMModelRun, WebPagePair


class DetectorModelTests(TestCase):
    def test_dataset_source_is_created(self):
        source = DatasetSource.objects.create(name="DS", original_file_path="data/near_duplicate_dataset/DS.db")

        self.assertEqual(source.name, "DS")
        self.assertEqual(source.total_pairs, 0)

    def test_web_page_pair_is_created_with_normalized_label(self):
        source = DatasetSource.objects.create(name="DS")
        pair = WebPagePair.objects.create(
            source=source,
            external_id="1",
            html_a="<html><body>A</body></html>",
            html_b="<html><body>B</body></html>",
            label="near_duplicate",
            raw_label="Near-duplicate",
            html_a_hash="a" * 64,
            html_b_hash="b" * 64,
        )

        self.assertEqual(pair.label, "near_duplicate")

    def test_kernel_feature_vector_is_associated_to_pair(self):
        source = DatasetSource.objects.create(name="DS")
        pair = WebPagePair.objects.create(
            source=source,
            external_id="1",
            html_a="<html></html>",
            html_b="<html></html>",
            label="clone",
            html_a_hash="a" * 64,
            html_b_hash="b" * 64,
        )
        vector = KernelFeatureVector.objects.create(
            pair=pair,
            as_is_subtree_kernel=1,
            as_is_subset_tree_kernel=1,
            as_is_partial_tree_kernel=1,
            only_body_subtree_kernel=1,
            only_body_subset_tree_kernel=1,
            only_body_partial_tree_kernel=1,
            only_body_no_scripts_subtree_kernel=1,
            only_body_no_scripts_subset_tree_kernel=1,
            only_body_no_scripts_partial_tree_kernel=1,
            vector={},
        )

        self.assertEqual(pair.kernel_vector, vector)

    def test_svm_model_run_keeps_only_one_active_model(self):
        first = SVMModelRun.objects.create(model_path="first.joblib", is_active=True)
        second = SVMModelRun.objects.create(model_path="second.joblib", is_active=True)

        first.refresh_from_db()
        second.refresh_from_db()
        self.assertFalse(first.is_active)
        self.assertTrue(second.is_active)
