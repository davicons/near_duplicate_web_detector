from django.urls import path

from detector.views import DatasetPairHtmlUploadView, SVMPredictView, TreeKernelVectorView


urlpatterns = [
    path("tree-kernel-vector/", TreeKernelVectorView.as_view(), name="tree-kernel-vector"),
    path("svm-predict/", SVMPredictView.as_view(), name="svm-predict"),
    path("dataset-pairs/upload-html/", DatasetPairHtmlUploadView.as_view(), name="dataset-pair-upload-html"),
]
