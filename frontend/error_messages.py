"""Localized user-facing API error messages."""

from frontend.i18n import DEFAULT_LANGUAGE, translate


ERROR_CODE_KEYS = {
    "timeout": "error.timeout",
    "connection_error": "error.connection_error",
    "request_error": "error.request_error",
    "http_error": "error.http_error",
    "invalid_response": "error.invalid_response",
    "invalid_query_plan": "error.invalid_query_plan",
    "bad_request": "error.bad_request",
    "not_found": "error.not_found",
    "method_not_allowed": "error.method_not_allowed",
    "payload_too_large": "error.payload_too_large",
    "unsupported_media_type": "error.unsupported_media_type",
    "unprocessable_entity": "error.unprocessable_entity",
    "request_validation_error": "error.request_validation_error",
    "internal_server_error": "error.internal_server_error",
    "server_error": "error.server_error",
}


ERROR_DETAIL_KEYS = {
    (
        "bad_request",
        "Invalid filename.",
    ): "error.invalid_filename",
    (
        "bad_request",
        "File is empty.",
    ): "error.empty_file",
    (
        "bad_request",
        "Invalid Content-Length.",
    ): "error.invalid_content_length",
    (
        "payload_too_large",
        "File size exceeds limit.",
    ): "error.file_size_limit",
    (
        "payload_too_large",
        "Request size exceeds limit.",
    ): "error.request_size_limit",
    (
        "unprocessable_entity",
        "Invalid or unreadable dataset.",
    ): "error.invalid_dataset",
    (
        "unprocessable_entity",
        "Invalid query plan.",
    ): "error.query_plan_invalid",
}


def translate_api_error(
    code: str,
    detail: str,
    language: str = DEFAULT_LANGUAGE,
) -> str:
    """Return a safe, localized message for an API error."""

    key = ERROR_DETAIL_KEYS.get(
        (code, detail),
        ERROR_CODE_KEYS.get(
            code,
            "error.http_error",
        ),
    )

    return translate(
        key,
        language=language,
    )
