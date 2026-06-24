from rest_framework import serializers


class TreeKernelVectorSerializer(serializers.Serializer):
    html_a = serializers.CharField(trim_whitespace=True, allow_blank=False)
    html_b = serializers.CharField(trim_whitespace=True, allow_blank=False)
