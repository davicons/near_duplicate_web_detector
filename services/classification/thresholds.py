from django.conf import settings


class ThresholdClassifier:
    def __init__(self, clone_threshold=None, near_duplicate_threshold=None):
        self.clone_threshold = clone_threshold or settings.BASELINE_CLONE_THRESHOLD
        self.near_duplicate_threshold = near_duplicate_threshold or settings.BASELINE_NEAR_DUPLICATE_THRESHOLD

    @property
    def thresholds(self):
        return {
            "clone": self.clone_threshold,
            "near_duplicate": self.near_duplicate_threshold,
            "calibration_required": True,
        }

    def classify(self, similarity):
        if similarity >= self.clone_threshold:
            return "clone"
        if similarity >= self.near_duplicate_threshold:
            return "near_duplicate"
        return "distinct"
