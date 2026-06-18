from rest_framework import serializers

from apps.webstates.models import WebState


class WebStateSerializer(serializers.ModelSerializer):
    class Meta:
        model = WebState
        fields = [
            "id",
            "source_url",
            "final_url",
            "title",
            "http_status",
            "screenshot",
            "load_time_ms",
            "created_at",
        ]


class StateCaptureSerializer(serializers.Serializer):
    url = serializers.URLField(max_length=2048)
