from pathlib import Path
from tempfile import TemporaryDirectory

from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from detector.models import DatasetSource, KernelFeatureVector, WebPagePair
from detector.services.ml.feature_builder import build_kernel_features_for_source
from detector.services.ml.svm_trainer import train_svm_classifier_from_postgres
from detector.tests.test_svm_utils import create_balanced_source


class SVMApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_svm_predict_returns_200_when_model_exists(self):
        create_balanced_source("DS")
        build_kernel_features_for_source("DS")
        with TemporaryDirectory() as directory:
            output = Path(directory) / "svm_classifier_v3.joblib"
            train_svm_classifier_from_postgres("DS", str(output), test_size=0.5, use_grid_search=False)

            response = self.client.post(
                "/api/detector/svm-predict/",
                {
                    "html_a": "<html><body><main><h1>A</h1></main></body></html>",
                    "html_b": "<html><body><main><h1>B</h1></main></body></html>",
                },
                format="json",
            )

            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.data["version"], "svm_classifier:v3")
            self.assertIn(response.data["prediction"], {"clone", "near_duplicate", "distinct"})

    def test_svm_predict_rejects_missing_html(self):
        response = self.client.post(
            "/api/detector/svm-predict/",
            {"html_a": "<html></html>"},
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("html_b", response.data["error"])

    @override_settings(SVM_CLASSIFIER_MODEL_PATH=Path("missing-model-for-test.joblib"))
    def test_svm_predict_returns_503_when_model_is_missing(self):
        response = self.client.post(
            "/api/detector/svm-predict/",
            {
                "html_a": "<html><body>A</body></html>",
                "html_b": "<html><body>B</body></html>",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.data["error"], "SVM model artifact not found. Train the model first.")

    def test_upload_html_for_dataset_pair(self):
        source = DatasetSource.objects.create(name="SS")
        pair = WebPagePair.objects.create(
            source=source,
            external_id="app|crawl|index|state2",
            html_a="",
            html_b="",
            label="near_duplicate",
            metadata={"html_pending_upload": True},
        )

        response = self.client.post(
            "/api/detector/dataset-pairs/upload-html/",
            {
                "pair_id": pair.id,
                "html_a": "<html><body><main><h1>A</h1></main></body></html>",
                "html_b": "<html><body><main><h1>B</h1></main></body></html>",
            },
            format="json",
        )

        pair.refresh_from_db()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(pair.html_a_hash), 64)
        self.assertEqual(len(pair.html_b_hash), 64)
        self.assertFalse(pair.metadata["html_pending_upload"])
        self.assertEqual(KernelFeatureVector.objects.count(), 0)
