from django.urls import path

from detector.views import TreeKernelVectorView


urlpatterns = [
    path("tree-kernel-vector/", TreeKernelVectorView.as_view(), name="tree-kernel-vector"),
]
