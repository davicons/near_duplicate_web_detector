import json

from django.core.management.base import BaseCommand, CommandError

from detector.services.ml.feature_builder import build_kernel_features_for_source


class Command(BaseCommand):
    help = "Build and persist tree_kernel_vector:v2 features for imported pairs."

    def add_arguments(self, parser):
        parser.add_argument("--source", choices=("DS", "SS", "TS"), required=True)
        parser.add_argument("--limit", type=int)
        parser.add_argument("--batch-size", type=int, default=100)
        parser.add_argument("--force", action="store_true")
        parser.add_argument("--output-csv")

    def handle(self, *args, **options):
        try:
            result = build_kernel_features_for_source(
                source_name=options["source"],
                limit=options["limit"],
                batch_size=options["batch_size"],
                force=options["force"],
                output_csv=options["output_csv"],
            )
        except Exception as exc:
            raise CommandError(str(exc)) from exc
        self.stdout.write(json.dumps(result, indent=2, sort_keys=True))
