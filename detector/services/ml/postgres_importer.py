import hashlib

from django.db import transaction

from detector.models import DatasetSource, WebPagePair
from detector.services.ml.external_dataset_loader import ExternalNearDuplicateDatasetLoader


def import_near_duplicate_dataset_to_postgres(
    db_path: str,
    source_name: str,
    table_name: str | None = None,
    html_a_column: str | None = None,
    html_b_column: str | None = None,
    label_column: str | None = None,
    id_column: str | None = None,
    limit: int | None = None,
    offset: int = 0,
    batch_size: int = 500,
) -> dict:
    loader = ExternalNearDuplicateDatasetLoader(
        db_path=db_path,
        table_name=table_name,
        html_a_column=html_a_column,
        html_b_column=html_b_column,
        label_column=label_column,
        id_column=id_column,
        allow_state_references=True,
    )
    loader.resolve_schema()
    source, _ = DatasetSource.objects.get_or_create(
        name=source_name,
        defaults={"original_file_path": db_path},
    )
    if source.original_file_path != db_path:
        source.original_file_path = db_path
        source.save(update_fields=["original_file_path"])

    existing_ids = set(
        WebPagePair.objects.filter(source=source).exclude(external_id="").values_list("external_id", flat=True)
    )
    stats = {
        "source_name": source_name,
        "total_read": 0,
        "total_created": 0,
        "total_skipped": 0,
        "total_errors": 0,
    }
    batch: list[WebPagePair] = []

    def flush() -> None:
        if not batch:
            return
        with transaction.atomic():
            WebPagePair.objects.bulk_create(batch, batch_size=batch_size, ignore_conflicts=True)
        stats["total_created"] += len(batch)
        batch.clear()

    for pair in loader.iter_pairs(limit=limit, offset=offset):
        stats["total_read"] += 1
        html_a = pair["html_a"]
        html_b = pair["html_b"]
        external_id = pair["external_id"]
        if external_id and external_id in existing_ids:
            stats["total_skipped"] += 1
            continue

        batch.append(
            WebPagePair(
                source=source,
                external_id=external_id,
                html_a=html_a,
                html_b=html_b,
                label=pair["label"],
                raw_label=pair["raw_label"],
                metadata=pair["metadata"],
                html_a_hash=_sha256(html_a) if html_a.strip() else "",
                html_b_hash=_sha256(html_b) if html_b.strip() else "",
            )
        )
        if external_id:
            existing_ids.add(external_id)
        if len(batch) >= batch_size:
            flush()

    flush()
    source.total_pairs = WebPagePair.objects.filter(source=source).count()
    source.save(update_fields=["total_pairs"])
    stats["dataset_total_pairs"] = source.total_pairs
    return stats


def _sha256(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()
