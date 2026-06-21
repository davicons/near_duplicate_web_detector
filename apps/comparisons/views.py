from django.conf import settings

from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.exceptions import build_error_payload
from apps.comparisons.models import Comparison
from apps.comparisons.serializers import ComparisonSerializer, StateCompareSerializer, UrlCompareSerializer
from apps.webstates.models import WebState
from services.classification.thresholds import ThresholdClassifier
from services.crawler.capture import CaptureError, CaptureService
from services.crawler.security import UrlRejectedError, validate_public_http_url
from services.dom.normalizer import DomNormalizer
from services.similarity.combined_kernel import CombinedTreeKernel
from services.similarity.structural_baseline import StructuralBaselineSimilarity
from services.similarity.tree_kernels import PartialTreeKernel, SubsetTreeKernel, SubtreeKernel


class ComparisonListView(APIView):
    @extend_schema(responses=ComparisonSerializer(many=True))
    def get(self, request):
        serializer = ComparisonSerializer(Comparison.objects.all(), many=True)
        return Response(serializer.data)


class StateCompareView(APIView):
    @extend_schema(request=StateCompareSerializer, responses={201: ComparisonSerializer})
    def post(self, request):
        serializer = StateCompareSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            state_a = WebState.objects.get(pk=serializer.validated_data["state_a_id"])
            state_b = WebState.objects.get(pk=serializer.validated_data["state_b_id"])
        except WebState.DoesNotExist:
            return Response(
                build_error_payload("state_not_found", "One or both states do not exist."),
                status=status.HTTP_404_NOT_FOUND,
            )

        comparison = _create_comparison(state_a, state_b, serializer.validated_data.get("algorithm", "tree_kernel_combined_v1"))
        return Response(ComparisonSerializer(comparison).data, status=status.HTTP_201_CREATED)


class UrlCompareView(APIView):
    @extend_schema(request=UrlCompareSerializer, responses={201: ComparisonSerializer})
    def post(self, request):
        serializer = UrlCompareSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            url_a = validate_public_http_url(serializer.validated_data["url_a"])
            url_b = validate_public_http_url(serializer.validated_data["url_b"])
            state_a = _capture_state(url_a)
            state_b = _capture_state(url_b)
        except UrlRejectedError as exc:
            return Response(
                build_error_payload("url_rejected", str(exc)),
                status=status.HTTP_400_BAD_REQUEST,
            )
        except CaptureError as exc:
            return Response(
                build_error_payload("capture_failed", str(exc)),
                status=status.HTTP_502_BAD_GATEWAY,
            )

        comparison = _create_comparison(state_a, state_b, serializer.validated_data.get("algorithm", "tree_kernel_combined_v1"))
        return Response(ComparisonSerializer(comparison).data, status=status.HTTP_201_CREATED)


def _capture_state(url):
    capture = CaptureService().capture(url)
    normalized_dom = DomNormalizer().normalize(capture.html)
    return WebState.objects.create(
        source_url=url,
        final_url=capture.final_url,
        title=capture.title,
        http_status=capture.http_status,
        raw_html=capture.html,
        normalized_dom=normalized_dom,
        screenshot=capture.screenshot_relative_path,
        load_time_ms=capture.load_time_ms,
    )


def _get_similarity_service(algorithm):
    services = {
        "structural_baseline_v1": StructuralBaselineSimilarity(),
        "tree_kernel_combined_v1": CombinedTreeKernel(
            weights=settings.TK_WEIGHTS,
            lambda_=settings.TK_LAMBDA,
            mu=settings.TK_MU,
        ),
        "tree_kernel_stk_v1": SubtreeKernel(lambda_=settings.TK_LAMBDA),
        "tree_kernel_sstk_v1": SubsetTreeKernel(lambda_=settings.TK_LAMBDA),
        "tree_kernel_ptk_v1": PartialTreeKernel(lambda_=settings.TK_LAMBDA, mu=settings.TK_MU),
    }
    return services.get(algorithm, services["tree_kernel_combined_v1"])


def _create_comparison(state_a, state_b, algorithm="tree_kernel_combined_v1"):
    service = _get_similarity_service(algorithm)
    result = service.compare(state_a.normalized_dom, state_b.normalized_dom)
    classifier = ThresholdClassifier()
    classification = classifier.classify(result.similarity)
    return Comparison.objects.create(
        state_a=state_a,
        state_b=state_b,
        similarity=result.similarity,
        classification=classification,
        metrics=result.metrics,
        algorithm=service.name,
        thresholds=classifier.thresholds,
    )
