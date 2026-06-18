from rest_framework import serializers

from apps.comparisons.models import Comparison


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


class UrlCompareSerializer(serializers.Serializer):
    url_a = serializers.URLField(max_length=2048)
    url_b = serializers.URLField(max_length=2048)
