from django.urls import path

from apps.comparisons.views import ComparisonListView, StateCompareView, UrlCompareView


urlpatterns = [
    path("comparisons/", ComparisonListView.as_view(), name="comparison-list"),
    path("states/compare/", StateCompareView.as_view(), name="state-compare"),
    path("urls/compare/", UrlCompareView.as_view(), name="url-compare"),
]
