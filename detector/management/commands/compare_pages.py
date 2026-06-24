import json
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from detector.services.structural_baseline import compare_structural_baseline
from detector.services.tree_kernels.kernel_vector import compute_tree_kernel_vector


class Command(BaseCommand):
    help = "Compare two HTML files with structural_baseline or tree_kernel_vector."

    def add_arguments(self, parser):
        parser.add_argument("page_a", type=str)
        parser.add_argument("page_b", type=str)
        parser.add_argument(
            "--mode",
            choices=("structural_baseline", "tree_kernel_vector"),
            default="structural_baseline",
        )

    def handle(self, *args, **options):
        html_a = self._read_html(options["page_a"])
        html_b = self._read_html(options["page_b"])

        if options["mode"] == "tree_kernel_vector":
            result = compute_tree_kernel_vector(html_a, html_b)
        else:
            result = compare_structural_baseline(html_a, html_b)

        self.stdout.write(json.dumps(result, indent=2, sort_keys=True))

    def _read_html(self, path_value: str) -> str:
        path = Path(path_value)
        if not path.exists() or not path.is_file():
            raise CommandError(f"HTML file not found: {path_value}")
        content = path.read_text(encoding="utf-8")
        if not content.strip():
            raise CommandError(f"HTML file is empty: {path_value}")
        return content
