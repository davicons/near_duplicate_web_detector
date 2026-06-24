from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from detector.serializers import TreeKernelVectorSerializer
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
