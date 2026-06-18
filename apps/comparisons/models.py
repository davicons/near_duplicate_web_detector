from django.db import models

from apps.webstates.models import WebState


class Comparison(models.Model):
    CLASS_CLONE = "clone"
    CLASS_NEAR_DUPLICATE = "near_duplicate"
    CLASS_DISTINCT = "distinct"

    CLASSIFICATION_CHOICES = [
        (CLASS_CLONE, "Clone"),
        (CLASS_NEAR_DUPLICATE, "Near duplicate"),
        (CLASS_DISTINCT, "Distinct"),
    ]

    state_a = models.ForeignKey(WebState, related_name="comparisons_as_a", on_delete=models.CASCADE)
    state_b = models.ForeignKey(WebState, related_name="comparisons_as_b", on_delete=models.CASCADE)
    similarity = models.FloatField()
    classification = models.CharField(max_length=32, choices=CLASSIFICATION_CHOICES)
    metrics = models.JSONField(default=dict)
    algorithm = models.CharField(max_length=128, default="structural_baseline_v1")
    thresholds = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.state_a_id} vs {self.state_b_id}: {self.classification}"
