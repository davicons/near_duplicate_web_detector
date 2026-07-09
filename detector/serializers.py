from rest_framework import serializers


class TreeKernelVectorSerializer(serializers.Serializer):
    html_a = serializers.CharField(trim_whitespace=True, allow_blank=False)
    html_b = serializers.CharField(trim_whitespace=True, allow_blank=False)


class DatasetPairHtmlUploadSerializer(serializers.Serializer):
    pair_id = serializers.IntegerField(required=False, min_value=1)
    source = serializers.ChoiceField(choices=("DS", "SS", "TS"), required=False)
    external_id = serializers.CharField(required=False, allow_blank=False, trim_whitespace=True)
    html_a = serializers.CharField(trim_whitespace=True, allow_blank=False)
    html_b = serializers.CharField(trim_whitespace=True, allow_blank=False)

    def validate(self, attrs):
        has_pair_id = "pair_id" in attrs
        has_external_reference = "source" in attrs and "external_id" in attrs
        if has_pair_id == has_external_reference:
            raise serializers.ValidationError("Provide either pair_id or source + external_id.")
        return attrs
