from pathlib import Path
from tempfile import TemporaryDirectory

from django.test import TestCase

from detector.services.ml.feature_builder import build_kernel_features_for_source
from detector.services.ml.predictor import predict_html_pair_with_svm
from detector.services.ml.svm_trainer import train_svm_classifier_from_postgres
from detector.tests.test_svm_utils import create_balanced_source


class PredictorTests(TestCase):
    def test_predicts_html_pair_with_trained_model(self):
        create_balanced_source("DS")
        build_kernel_features_for_source("DS")
        with TemporaryDirectory() as directory:
            output = Path(directory) / "svm_classifier_v3.joblib"
            train_svm_classifier_from_postgres("DS", str(output), test_size=0.5, use_grid_search=False)

            result = predict_html_pair_with_svm(
                "<html><body><main><h1>A</h1></main></body></html>",
                "<html><body><main><h1>B</h1></main></body></html>",
                model_path=str(output),
            )

            self.assertIn(result["prediction"], {"clone", "near_duplicate", "distinct"})
            self.assertEqual(set(result["probabilities"]), {"clone", "near_duplicate", "distinct"})
            self.assertEqual(len(result["similarity_vector"]), 9)
