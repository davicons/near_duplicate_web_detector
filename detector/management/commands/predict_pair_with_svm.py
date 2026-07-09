import json
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from detector.services.ml.predictor import predict_html_pair_with_svm


class Command(BaseCommand):
    help = "Predict clone, near_duplicate, or distinct for two HTML files with svm_classifier:v3."

    def add_arguments(self, parser):
        parser.add_argument("page_a", type=str)
        parser.add_argument("page_b", type=str)
        parser.add_argument("--model")

    def handle(self, *args, **options):
        try:
            result = predict_html_pair_with_svm(
                self._read_html(options["page_a"]),
                self._read_html(options["page_b"]),
                model_path=options["model"],
            )
        except Exception as exc:
            raise CommandError(str(exc)) from exc
        self.stdout.write(json.dumps(result, indent=2, sort_keys=True))

    def _read_html(self, path_value: str) -> str:
        path = Path(path_value)
        if not path.exists() or not path.is_file():
            raise CommandError(f"HTML file not found: {path_value}")
        content = path.read_text(encoding="utf-8")
        if not content.strip():
            raise CommandError(f"HTML file is empty: {path_value}")
        return content
