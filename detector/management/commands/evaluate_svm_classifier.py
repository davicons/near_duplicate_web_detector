import json

from django.core.management.base import BaseCommand, CommandError

from detector.services.ml.svm_evaluator import evaluate_svm_classifier_from_postgres


class Command(BaseCommand):
    help = "Evaluate svm_classifier:v3 against persisted kernel features."

    def add_arguments(self, parser):
        parser.add_argument("--source", choices=("DS", "SS", "TS"), required=True)
        parser.add_argument("--model")
        parser.add_argument("--limit", type=int)
        parser.add_argument("--report")

    def handle(self, *args, **options):
        try:
            result = evaluate_svm_classifier_from_postgres(
                source_name=options["source"],
                model_path=options["model"],
                limit=options["limit"],
                report_output_path=options["report"],
            )
        except Exception as exc:
            raise CommandError(str(exc)) from exc
        self.stdout.write(json.dumps(result, indent=2, sort_keys=True))
