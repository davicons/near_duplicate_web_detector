from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score, precision_score, recall_score
from sklearn.model_selection import GridSearchCV, StratifiedKFold, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

from detector.models import DatasetSource, KernelFeatureVector, SVMModelRun
from detector.services.ml.feature_builder import FEATURE_COLUMNS as FEATURE_COLUMNS
from detector.services.ml.label_normalizer import ID_TO_LABEL, LABELS, LABEL_TO_ID
from detector.services.ml.model_registry import save_model_artifact


def load_features_from_postgres(source_name: str, limit: int | None = None) -> pd.DataFrame:
    source = DatasetSource.objects.get(name=source_name)
    queryset = KernelFeatureVector.objects.select_related("pair").filter(pair__source=source).order_by("pair_id")
    if limit is not None:
        queryset = queryset[:limit]
    rows = []
    for feature_vector in queryset:
        row = {
            "pair_id": feature_vector.pair_id,
            "label": feature_vector.pair.label,
            "label_id": LABEL_TO_ID[feature_vector.pair.label],
        }
        row.update({column: getattr(feature_vector, column) for column in FEATURE_COLUMNS})
        rows.append(row)
    return pd.DataFrame(rows, columns=["pair_id", "label", "label_id", *FEATURE_COLUMNS])


def train_svm_classifier_from_postgres(
    source_name: str = "DS",
    model_output_path: str | None = None,
    test_size: float = 0.2,
    random_state: int = 42,
    use_grid_search: bool = True,
    limit: int | None = None,
) -> dict:
    df = load_features_from_postgres(source_name, limit=limit)
    _validate_training_data(df)
    x = df[FEATURE_COLUMNS]
    y = df["label_id"]
    x_train, x_test, y_train, y_test = train_test_split(
        x,
        y,
        test_size=test_size,
        random_state=random_state,
        stratify=y,
    )

    pipeline = Pipeline(
        [
            ("scaler", StandardScaler()),
            ("svc", SVC(class_weight="balanced", probability=True)),
        ]
    )
    best_params: dict = {}
    if use_grid_search:
        min_class_count = int(y_train.value_counts().min())
        if min_class_count >= 2:
            cv = StratifiedKFold(n_splits=min(3, min_class_count), shuffle=True, random_state=random_state)
            search = GridSearchCV(
                pipeline,
                {
                    "svc__kernel": ["rbf", "linear"],
                    "svc__C": [0.1, 1, 10],
                    "svc__gamma": ["scale", "auto"],
                },
                scoring="f1_macro",
                cv=cv,
            )
            search.fit(x_train, y_train)
            pipeline = search.best_estimator_
            best_params = search.best_params_
        else:
            pipeline.fit(x_train, y_train)
    else:
        pipeline.fit(x_train, y_train)

    predictions = pipeline.predict(x_test)
    metrics = _classification_metrics(y_test, predictions)
    metrics.update(
        {
            "best_params": best_params,
            "feature_columns": FEATURE_COLUMNS,
            "training_source": source_name,
            "model_version": "svm_classifier:v3",
            "total_samples": int(len(df)),
        }
    )
    label_distribution = df["label"].value_counts().to_dict()
    artifact = {
        "version": "svm_classifier:v3",
        "pipeline": pipeline,
        "feature_columns": FEATURE_COLUMNS,
        "label_to_id": LABEL_TO_ID,
        "id_to_label": ID_TO_LABEL,
        "metrics": metrics,
        "trained_at": datetime.now(timezone.utc).isoformat(),
    }
    path = save_model_artifact(artifact, model_output_path)
    source = DatasetSource.objects.get(name=source_name)
    run = SVMModelRun.objects.create(
        version="svm_classifier:v3",
        model_path=str(Path(path)),
        training_source=source,
        training_pairs_count=len(df),
        feature_generator_version="tree_kernel_vector:v2",
        metrics=metrics,
        parameters={
            "test_size": test_size,
            "random_state": random_state,
            "use_grid_search": use_grid_search,
            "best_params": best_params,
        },
        label_distribution=label_distribution,
        is_active=True,
    )
    return {"model_path": str(path), "model_run_id": run.id, "metrics": metrics, "label_distribution": label_distribution}


def _validate_training_data(df: pd.DataFrame) -> None:
    if df.empty:
        raise ValueError("No kernel features found for SVM training. Run build_kernel_features first.")
    if df["label_id"].nunique() < 2:
        raise ValueError("SVM training requires at least two classes.")
    if df["label_id"].value_counts().min() < 2:
        raise ValueError("SVM training requires at least two samples per class for stratified split.")


def _classification_metrics(y_true, y_pred) -> dict:
    labels = list(ID_TO_LABEL.keys())
    return {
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
    }
