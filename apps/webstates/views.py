from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.exceptions import build_error_payload
from apps.webstates.models import WebState
from apps.webstates.serializers import StateCaptureSerializer, WebStateSerializer
from services.crawler.capture import CaptureError, CaptureService
from services.crawler.security import UrlRejectedError, validate_public_http_url
from services.dom.normalizer import DomNormalizer


class StateListView(APIView):
    @extend_schema(responses=WebStateSerializer(many=True))
    def get(self, request):
        serializer = WebStateSerializer(WebState.objects.all(), many=True, context={"request": request})
        return Response(serializer.data)


class StateCaptureView(APIView):
    @extend_schema(request=StateCaptureSerializer, responses={201: WebStateSerializer})
    def post(self, request):
        serializer = StateCaptureSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            url = validate_public_http_url(serializer.validated_data["url"])
            capture = CaptureService().capture(url)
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

        normalized_dom = DomNormalizer().normalize(capture.html)
        state = WebState.objects.create(
            source_url=url,
            final_url=capture.final_url,
            title=capture.title,
            http_status=capture.http_status,
            raw_html=capture.html,
            normalized_dom=normalized_dom,
            screenshot=capture.screenshot_relative_path,
            load_time_ms=capture.load_time_ms,
        )
        return Response(WebStateSerializer(state, context={"request": request}).data, status=status.HTTP_201_CREATED)
