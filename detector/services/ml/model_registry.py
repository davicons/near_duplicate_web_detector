from pathlib import Path

import joblib
from django.conf import settings
from django.db import transaction

from detector.models import SVMModelRun


def get_default_model_path() -> Path:
    return Path(settings.SVM_CLASSIFIER_MODEL_PATH)


def load_model_artifact(model_path: str | Path | None = None) -> dict:
    path = Path(model_path) if model_path else _resolve_active_or_default_path()
    if not path.exists():
        raise FileNotFoundError("SVM model artifact not found. Train the model first.")
    return joblib.load(path)


def save_model_artifact(artifact: dict, model_path: str | Path | None = None) -> Path:
    path = Path(model_path) if model_path else get_default_model_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(artifact, path)
    return path


def get_active_model_run() -> SVMModelRun | None:
    return SVMModelRun.objects.filter(is_active=True).order_by("-created_at").first()


def activate_model_run(model_run: SVMModelRun) -> None:
    with transaction.atomic():
        SVMModelRun.objects.exclude(pk=model_run.pk).filter(is_active=True).update(is_active=False)
        if not model_run.is_active:
            model_run.is_active = True
            model_run.save(update_fields=["is_active"])


def _resolve_active_or_default_path() -> Path:
    active = get_active_model_run()
    if active:
        return Path(active.model_path)
    return get_default_model_path()
