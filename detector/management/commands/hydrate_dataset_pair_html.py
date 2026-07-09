import json

from django.core.management.base import BaseCommand, CommandError

from detector.services.ml.html_hydrator import hydrate_pair_html_from_metadata_urls


class Command(BaseCommand):
    help = "Hydrate imported dataset pair HTML from state URLs stored in metadata."

    def add_arguments(self, parser):
        parser.add_argument("--source", choices=("DS", "SS", "TS"), required=True)
        parser.add_argument("--limit", type=int)
        parser.add_argument("--timeout", type=int, default=15)
        parser.add_argument("--force", action="store_true")

    def handle(self, *args, **options):
        try:
            result = hydrate_pair_html_from_metadata_urls(
                source_name=options["source"],
                limit=options["limit"],
                timeout_seconds=options["timeout"],
                force=options["force"],
            )
        except Exception as exc:
            raise CommandError(str(exc)) from exc
        self.stdout.write(json.dumps(result, indent=2, sort_keys=True))
