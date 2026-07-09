import json

from django.core.management.base import BaseCommand, CommandError

from detector.services.ml.postgres_importer import import_near_duplicate_dataset_to_postgres


class Command(BaseCommand):
    help = "Import labelled page pairs from an external dataset DB into PostgreSQL via Django ORM."

    def add_arguments(self, parser):
        parser.add_argument("db_path", type=str)
        parser.add_argument("--source", choices=("DS", "SS", "TS"), required=True)
        parser.add_argument("--table", dest="table_name")
        parser.add_argument("--html-a-column", dest="html_a_column")
        parser.add_argument("--html-b-column", dest="html_b_column")
        parser.add_argument("--label-column", dest="label_column")
        parser.add_argument("--id-column", dest="id_column")
        parser.add_argument("--limit", type=int)
        parser.add_argument("--offset", type=int, default=0)
        parser.add_argument("--batch-size", type=int, default=500)

    def handle(self, *args, **options):
        try:
            result = import_near_duplicate_dataset_to_postgres(
                db_path=options["db_path"],
                source_name=options["source"],
                table_name=options["table_name"],
                html_a_column=options["html_a_column"],
                html_b_column=options["html_b_column"],
                label_column=options["label_column"],
                id_column=options["id_column"],
                limit=options["limit"],
                offset=options["offset"],
                batch_size=options["batch_size"],
            )
        except Exception as exc:
            raise CommandError(str(exc)) from exc
        self.stdout.write(json.dumps(result, indent=2, sort_keys=True))
