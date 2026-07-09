import pandas as pd

from detector.services.ml.label_normalizer import ID_TO_LABEL
from detector.services.ml.model_registry import load_model_artifact
from detector.services.ml.svm_trainer import FEATURE_COLUMNS
from detector.services.tree_kernels.kernel_vector import VECTOR_VERSION, compute_tree_kernel_vector


def predict_html_pair_with_svm(html_a: str, html_b: str, model_path: str | None = None) -> dict:
    vector_result = compute_tree_kernel_vector(html_a, html_b)
    similarity_vector = vector_result["similarity_vector"]
    artifact = load_model_artifact(model_path)
    feature_columns = artifact.get("feature_columns", FEATURE_COLUMNS)
    features = pd.DataFrame([[similarity_vector[column] for column in feature_columns]], columns=feature_columns)
    pipeline = artifact["pipeline"]
    prediction_id = int(pipeline.predict(features)[0])
    probabilities = _predict_probabilities(pipeline, features)
    return {
        "version": "svm_classifier:v3",
        "feature_generator": VECTOR_VERSION,
        "prediction": ID_TO_LABEL[prediction_id],
        "probabilities": probabilities,
        "similarity_vector": similarity_vector,
    }


def _predict_probabilities(pipeline, features: pd.DataFrame) -> dict[str, float]:
    probabilities = {label: 0.0 for label in ID_TO_LABEL.values()}
    if not hasattr(pipeline, "predict_proba"):
        return probabilities
    values = pipeline.predict_proba(features)[0]
    for class_id, probability in zip(pipeline.classes_, values):
        probabilities[ID_TO_LABEL[int(class_id)]] = round(float(probability), 6)
    return probabilities
