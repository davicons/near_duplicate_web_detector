LABELS = ["clone", "near_duplicate", "distinct"]

LABEL_TO_ID = {
    "clone": 0,
    "near_duplicate": 1,
    "distinct": 2,
}

ID_TO_LABEL = {
    0: "clone",
    1: "near_duplicate",
    2: "distinct",
}


def normalize_label(raw_label: str) -> str:
    raw_value = str(raw_label if raw_label is not None else "").strip().lower()
    if raw_value in {"0", "1", "2"}:
        return {"0": "clone", "1": "near_duplicate", "2": "distinct"}[raw_value]
    value = " ".join(raw_value.replace("_", " ").replace("-", " ").split())
    aliases = {
        "clone": "clone",
        "near duplicate": "near_duplicate",
        "distinct": "distinct",
    }
    if value in aliases:
        return aliases[value]
    raise ValueError(f"Unknown near-duplicate label: {raw_label!r}")
