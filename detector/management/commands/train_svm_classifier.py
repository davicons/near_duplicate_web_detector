import json

from django.core.management.base import BaseCommand, CommandError

from detector.services.ml.svm_trainer import train_svm_classifier_from_postgres


class Command(BaseCommand):
    help = "Train svm_classifier:v3 from persisted kernel features."

    def add_arguments(self, parser):
        parser.add_argument("--source", default="DS", choices=("DS", "SS", "TS"))
        parser.add_argument("--output")
        parser.add_argument("--test-size", type=float, default=0.2)
        parser.add_argument("--random-state", type=int, default=42)
        parser.add_argument("--no-grid-search", action="store_true")
        parser.add_argument("--limit", type=int)

    def handle(self, *args, **options):
        try:
            result = train_svm_classifier_from_postgres(
                source_name=options["source"],
                model_output_path=options["output"],
                test_size=options["test_size"],
                random_state=options["random_state"],
                use_grid_search=not options["no_grid_search"],
                limit=options["limit"],
            )
        except Exception as exc:
            raise CommandError(str(exc)) from exc
        self.stdout.write(json.dumps(result, indent=2, sort_keys=True))
