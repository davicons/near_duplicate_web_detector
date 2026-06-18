from django.urls import path

from apps.webstates.views import StateCaptureView, StateListView


urlpatterns = [
    path("states/", StateListView.as_view(), name="state-list"),
    path("states/capture/", StateCaptureView.as_view(), name="state-capture"),
]
