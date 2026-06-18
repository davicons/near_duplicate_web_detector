from rest_framework.views import exception_handler


def uniform_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is None:
        return None

    response.data = build_error_payload(
        code=_error_code(exc, response.status_code),
        message=_error_message(response.data),
        details=response.data,
    )
    return response


def build_error_payload(code, message, details=None):
    return {
        "error": {
            "code": code,
            "message": message,
            "details": details or {},
        }
    }


def _error_code(exc, status_code):
    default_code = getattr(exc, "default_code", None)
    if default_code:
        return str(default_code)
    return f"http_{status_code}"


def _error_message(data):
    if isinstance(data, dict) and "detail" in data:
        return str(data["detail"])
    return "Request validation failed."
