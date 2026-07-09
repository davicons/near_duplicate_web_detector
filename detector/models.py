from django.db import models
from django.db.models import Q


class DatasetSource(models.Model):
    SOURCE_DS = "DS"
    SOURCE_SS = "SS"
    SOURCE_TS = "TS"

    SOURCE_CHOICES = [
        (SOURCE_DS, "DS"),
        (SOURCE_SS, "SS"),
        (SOURCE_TS, "TS"),
    ]

    name = models.CharField(max_length=20, choices=SOURCE_CHOICES, unique=True)
    original_file_path = models.CharField(max_length=500, blank=True)
    description = models.TextField(blank=True)
    imported_at = models.DateTimeField(auto_now_add=True)
    total_pairs = models.PositiveIntegerField(default=0)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class WebPagePair(models.Model):
    LABEL_CLONE = "clone"
    LABEL_NEAR_DUPLICATE = "near_duplicate"
    LABEL_DISTINCT = "distinct"

    LABEL_CHOICES = [
        (LABEL_CLONE, "Clone"),
        (LABEL_NEAR_DUPLICATE, "Near duplicate"),
        (LABEL_DISTINCT, "Distinct"),
    ]

    source = models.ForeignKey(DatasetSource, on_delete=models.CASCADE, related_name="pairs")
    external_id = models.CharField(max_length=255, blank=True, db_index=True)
    html_a = models.TextField(blank=True)
    html_b = models.TextField(blank=True)
    label = models.CharField(max_length=30, choices=LABEL_CHOICES, db_index=True)
    raw_label = models.CharField(max_length=100, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    html_a_hash = models.CharField(max_length=64, blank=True, db_index=True)
    html_b_hash = models.CharField(max_length=64, blank=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]
        constraints = [
            models.UniqueConstraint(
                fields=["source", "external_id"],
                condition=~Q(external_id=""),
                name="unique_non_empty_external_pair_id_per_source",
            ),
        ]
        indexes = [
            models.Index(fields=["source", "label"]),
            models.Index(fields=["html_a_hash", "html_b_hash"]),
        ]

    def __str__(self):
        return f"{self.source.name}:{self.external_id or self.pk}:{self.label}"


class KernelFeatureVector(models.Model):
    pair = models.OneToOneField(WebPagePair, on_delete=models.CASCADE, related_name="kernel_vector")
    version = models.CharField(max_length=50, default="tree_kernel_vector:v2")
    as_is_subtree_kernel = models.FloatField()
    as_is_subset_tree_kernel = models.FloatField()
    as_is_partial_tree_kernel = models.FloatField()
    only_body_subtree_kernel = models.FloatField()
    only_body_subset_tree_kernel = models.FloatField()
    only_body_partial_tree_kernel = models.FloatField()
    only_body_no_scripts_subtree_kernel = models.FloatField()
    only_body_no_scripts_subset_tree_kernel = models.FloatField()
    only_body_no_scripts_partial_tree_kernel = models.FloatField()
    vector = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"Kernel vector for pair {self.pair_id}"


class SVMModelRun(models.Model):
    version = models.CharField(max_length=50, default="svm_classifier:v3")
    model_path = models.CharField(max_length=500)
    training_source = models.ForeignKey(DatasetSource, null=True, blank=True, on_delete=models.SET_NULL)
    training_pairs_count = models.PositiveIntegerField(default=0)
    feature_generator_version = models.CharField(max_length=50, default="tree_kernel_vector:v2")
    metrics = models.JSONField(default=dict, blank=True)
    parameters = models.JSONField(default=dict, blank=True)
    label_distribution = models.JSONField(default=dict, blank=True)
    is_active = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["is_active", "created_at"])]

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.is_active:
            SVMModelRun.objects.exclude(pk=self.pk).filter(is_active=True).update(is_active=False)

    def __str__(self):
        return f"{self.version} ({'active' if self.is_active else 'inactive'})"
