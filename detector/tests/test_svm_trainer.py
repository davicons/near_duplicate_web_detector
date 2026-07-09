from pathlib import Path
from tempfile import TemporaryDirectory

from django.test import TestCase

from detector.models import SVMModelRun
from detector.services.ml.feature_builder import build_kernel_features_for_source
from detector.services.ml.svm_trainer import train_svm_classifier_from_postgres
from detector.tests.test_svm_utils import create_balanced_source


class SVMTrainerTests(TestCase):
    def test_trains_model_creates_artifact_and_registers_run(self):
        create_balanced_source("DS")
        build_kernel_features_for_source("DS")
        with TemporaryDirectory() as directory:
            output = Path(directory) / "svm_classifier_v3.joblib"

            result = train_svm_classifier_from_postgres(
                source_name="DS",
                model_output_path=str(output),
                test_size=0.5,
                use_grid_search=False,
            )

            self.assertTrue(output.exists())
            self.assertIn("macro_f1", result["metrics"])
            self.assertEqual(SVMModelRun.objects.count(), 1)
            self.assertTrue(SVMModelRun.objects.get().is_active)
