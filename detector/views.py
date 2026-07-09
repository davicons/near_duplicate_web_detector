from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from detector.models import DatasetSource, KernelFeatureVector, WebPagePair
from detector.serializers import DatasetPairHtmlUploadSerializer, TreeKernelVectorSerializer
from detector.services.ml.postgres_importer import _sha256
from detector.services.ml.predictor import predict_html_pair_with_svm
from detector.services.tree_kernels.kernel_vector import compute_tree_kernel_vector


class TreeKernelVectorView(APIView):
    @extend_schema(request=TreeKernelVectorSerializer, responses={200: dict})
    def post(self, request):
        serializer = TreeKernelVectorSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({"error": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

        result = compute_tree_kernel_vector(
            serializer.validated_data["html_a"],
            serializer.validated_data["html_b"],
        )
        return Response(result, status=status.HTTP_200_OK)


class SVMPredictView(APIView):
    @extend_schema(request=TreeKernelVectorSerializer, responses={200: dict, 503: dict})
    def post(self, request):
        serializer = TreeKernelVectorSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({"error": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

        try:
            result = predict_html_pair_with_svm(
                serializer.validated_data["html_a"],
                serializer.validated_data["html_b"],
            )
        except FileNotFoundError as exc:
            return Response({"error": str(exc)}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        return Response(result, status=status.HTTP_200_OK)


class DatasetPairHtmlUploadView(APIView):
    @extend_schema(request=DatasetPairHtmlUploadSerializer, responses={200: dict, 404: dict})
    def post(self, request):
        serializer = DatasetPairHtmlUploadSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({"error": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

        pair = self._get_pair(serializer.validated_data)
        if pair is None:
            return Response({"error": "Dataset pair not found."}, status=status.HTTP_404_NOT_FOUND)

        pair.html_a = serializer.validated_data["html_a"]
        pair.html_b = serializer.validated_data["html_b"]
        pair.html_a_hash = _sha256(pair.html_a)
        pair.html_b_hash = _sha256(pair.html_b)
        pair.metadata = {**pair.metadata, "html_pending_upload": False}
        pair.save(update_fields=["html_a", "html_b", "html_a_hash", "html_b_hash", "metadata"])
        KernelFeatureVector.objects.filter(pair=pair).delete()
        return Response(
            {
                "pair_id": pair.id,
                "source": pair.source.name,
                "external_id": pair.external_id,
                "label": pair.label,
                "html_a_hash": pair.html_a_hash,
                "html_b_hash": pair.html_b_hash,
                "feature_vector_invalidated": True,
            },
            status=status.HTTP_200_OK,
        )

    def _get_pair(self, attrs):
        if "pair_id" in attrs:
            return WebPagePair.objects.filter(pk=attrs["pair_id"]).first()
        source = DatasetSource.objects.filter(name=attrs["source"]).first()
        if source is None:
            return None
        return WebPagePair.objects.filter(source=source, external_id=attrs["external_id"]).first()
