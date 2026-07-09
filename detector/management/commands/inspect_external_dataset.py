import json

from django.core.management.base import BaseCommand, CommandError

from detector.services.ml.external_dataset_inspector import inspect_external_db


class Command(BaseCommand):
    help = "Inspect an external Near-Duplicate Study DataSet SQLite file without modifying it."

    def add_arguments(self, parser):
        parser.add_argument("db_path", type=str)

    def handle(self, *args, **options):
        try:
            result = inspect_external_db(options["db_path"])
        except Exception as exc:
            raise CommandError(str(exc)) from exc
        self.stdout.write(json.dumps(result, indent=2, sort_keys=True))
