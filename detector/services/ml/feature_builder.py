import csv
from pathlib import Path

from django.db import transaction

from detector.models import DatasetSource, KernelFeatureVector, WebPagePair
from detector.services.ml.label_normalizer import LABEL_TO_ID
from detector.services.tree_kernels.kernel_vector import VECTOR_VERSION, compute_tree_kernel_vector


FEATURE_COLUMNS = [
    "as_is_subtree_kernel",
    "as_is_subset_tree_kernel",
    "as_is_partial_tree_kernel",
    "only_body_subtree_kernel",
    "only_body_subset_tree_kernel",
    "only_body_partial_tree_kernel",
    "only_body_no_scripts_subtree_kernel",
    "only_body_no_scripts_subset_tree_kernel",
    "only_body_no_scripts_partial_tree_kernel",
]


def build_kernel_features_for_source(
    source_name: str,
    limit: int | None = None,
    batch_size: int = 100,
    force: bool = False,
    output_csv: str | None = None,
) -> dict:
    source = DatasetSource.objects.get(name=source_name)
    queryset = WebPagePair.objects.filter(source=source).exclude(html_a="").exclude(html_b="").order_by("id")
    if not force:
        queryset = queryset.filter(kernel_vector__isnull=True)
    if limit is not None:
        queryset = queryset[:limit]

    stats = {
        "source_name": source_name,
        "version": VECTOR_VERSION,
        "total_pairs": WebPagePair.objects.filter(source=source).count(),
        "total_pairs_with_html": queryset.count(),
        "total_processed": 0,
        "total_created": 0,
        "total_skipped": 0,
        "total_errors": 0,
    }
    csv_rows: list[dict] = []
    batch: list[KernelFeatureVector] = []

    for pair in queryset.iterator(chunk_size=batch_size):
        stats["total_processed"] += 1
        try:
            if force:
                KernelFeatureVector.objects.filter(pair=pair).delete()
            result = compute_tree_kernel_vector(pair.html_a, pair.html_b)
            vector = result["similarity_vector"]
            batch.append(_make_feature_vector(pair, vector))
            if output_csv:
                csv_rows.append(_make_csv_row(pair, vector))
        except Exception:
            stats["total_errors"] += 1
            continue

        if len(batch) >= batch_size:
            _flush_vectors(batch, batch_size)
            stats["total_created"] += len(batch)
            batch.clear()

    if batch:
        _flush_vectors(batch, batch_size)
        stats["total_created"] += len(batch)
    if not force:
        stats["total_skipped"] = stats["total_pairs"] - stats["total_processed"]
    if output_csv:
        _write_csv(output_csv, csv_rows)
    return stats


def _make_feature_vector(pair: WebPagePair, vector: dict[str, float]) -> KernelFeatureVector:
    values = {column: float(vector[column]) for column in FEATURE_COLUMNS}
    return KernelFeatureVector(pair=pair, version=VECTOR_VERSION, vector=vector, **values)


def _flush_vectors(batch: list[KernelFeatureVector], batch_size: int) -> None:
    with transaction.atomic():
        KernelFeatureVector.objects.bulk_create(batch, batch_size=batch_size, ignore_conflicts=True)


def _make_csv_row(pair: WebPagePair, vector: dict[str, float]) -> dict:
    row = {"pair_id": pair.id, "label": pair.label, "label_id": LABEL_TO_ID[pair.label]}
    row.update({column: vector[column] for column in FEATURE_COLUMNS})
    return row


def _write_csv(path_value: str, rows: list[dict]) -> None:
    path = Path(path_value)
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = ["pair_id", "label", "label_id", *FEATURE_COLUMNS]
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
