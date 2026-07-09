import json
from pathlib import Path

from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score, precision_score, recall_score

from detector.models import SVMModelRun
from detector.services.ml.label_normalizer import ID_TO_LABEL, LABELS
from detector.services.ml.model_registry import load_model_artifact
from detector.services.ml.svm_trainer import FEATURE_COLUMNS, load_features_from_postgres


def evaluate_svm_classifier_from_postgres(
    source_name: str,
    model_path: str | None = None,
    limit: int | None = None,
    report_output_path: str | None = None,
) -> dict:
    artifact = load_model_artifact(model_path)
    df = load_features_from_postgres(source_name, limit=limit)
    if df.empty:
        raise ValueError("No kernel features found for SVM evaluation. Run build_kernel_features first.")

    y_true = df["label_id"]
    y_pred = artifact["pipeline"].predict(df[FEATURE_COLUMNS])
    report = _evaluation_metrics(source_name, y_true, y_pred, df["label"].value_counts().to_dict())
    if report_output_path:
        path = Path(report_output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(report, indent=2, sort_keys=True), encoding="utf-8")
    if model_path is None:
        active = SVMModelRun.objects.filter(is_active=True).first()
        if active:
            metrics = dict(active.metrics)
            metrics.setdefault("evaluations", {})[source_name] = report
            active.metrics = metrics
            active.save(update_fields=["metrics"])
    return report


def _evaluation_metrics(source_name: str, y_true, y_pred, label_distribution: dict) -> dict:
    labels = list(ID_TO_LABEL.keys())
    return {
        "source_name": source_name,
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "macro_f1": float(f1_score(y_true, y_pred, average="macro", zero_division=0)),
        "weighted_f1": float(f1_score(y_true, y_pred, average="weighted", zero_division=0)),
        "precision_macro": float(precision_score(y_true, y_pred, average="macro", zero_division=0)),
        "recall_macro": float(recall_score(y_true, y_pred, average="macro", zero_division=0)),
        "classification_report": classification_report(
            y_true,
            y_pred,
            labels=labels,
            target_names=LABELS,
            zero_division=0,
            output_dict=True,
        ),
        "confusion_matrix": confusion_matrix(y_true, y_pred, labels=labels).tolist(),
        "total_samples": int(len(y_true)),
        "label_distribution": label_distribution,
    }
