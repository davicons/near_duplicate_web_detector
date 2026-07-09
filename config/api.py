REST_FRAMEWORK = {
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    "DEFAULT_PARSER_CLASSES": ["rest_framework.parsers.JSONParser"],
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "EXCEPTION_HANDLER": "apps.core.exceptions.uniform_exception_handler",
}


SPECTACULAR_SETTINGS = {
    "TITLE": "Near Duplicate Web Detector API",
    "DESCRIPTION": (
        "Academic API for capturing, normalizing, comparing, and classifying web states. "
        "The current implementation exposes a structural baseline, Tree Kernel-inspired vector generation, "
        "and an SVM classifier workflow over persisted vectors."
    ),
    "VERSION": "0.1.0",
    "SERVE_INCLUDE_SCHEMA": False,
}
