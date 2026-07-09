from pathlib import Path
from tempfile import TemporaryDirectory

from django.test import TestCase

from detector.services.ml.feature_builder import build_kernel_features_for_source
from detector.services.ml.svm_evaluator import evaluate_svm_classifier_from_postgres
from detector.services.ml.svm_trainer import train_svm_classifier_from_postgres
from detector.tests.test_svm_utils import create_balanced_source


class SVMEvaluatorTests(TestCase):
    def test_evaluates_model_against_postgres_features(self):
        create_balanced_source("DS")
        build_kernel_features_for_source("DS")
        with TemporaryDirectory() as directory:
            output = Path(directory) / "svm_classifier_v3.joblib"
            train_svm_classifier_from_postgres("DS", str(output), test_size=0.5, use_grid_search=False)

            report = evaluate_svm_classifier_from_postgres("DS", model_path=str(output))

            self.assertIn("macro_f1", report)
            self.assertIn("confusion_matrix", report)
            self.assertEqual(report["total_samples"], 6)
