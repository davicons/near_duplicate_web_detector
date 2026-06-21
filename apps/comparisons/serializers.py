from rest_framework import serializers

from apps.comparisons.models import Comparison

ALGORITHM_CHOICES = [
    ("structural_baseline_v1", "Structural Baseline"),
    ("tree_kernel_combined_v1", "Tree Kernel Combined (STK+SSTK+PTK)"),
    ("tree_kernel_stk_v1", "Subtree Kernel (STK)"),
    ("tree_kernel_sstk_v1", "Subset Tree Kernel (SSTK)"),
    ("tree_kernel_ptk_v1", "Partial Tree Kernel (PTK)"),
]


class ComparisonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comparison
        fields = [
            "id",
            "state_a",
            "state_b",
            "similarity",
            "classification",
            "metrics",
            "algorithm",
            "thresholds",
            "created_at",
        ]


class StateCompareSerializer(serializers.Serializer):
    state_a_id = serializers.IntegerField(min_value=1)
    state_b_id = serializers.IntegerField(min_value=1)
    algorithm = serializers.ChoiceField(choices=ALGORITHM_CHOICES, default="tree_kernel_combined_v1", required=False)


class UrlCompareSerializer(serializers.Serializer):
    url_a = serializers.URLField(max_length=2048)
    url_b = serializers.URLField(max_length=2048)
    algorithm = serializers.ChoiceField(choices=ALGORITHM_CHOICES, default="tree_kernel_combined_v1", required=False)
