"""Tests for localized API error messages."""

import json
from pathlib import Path

import pytest

from frontend.error_messages import translate_api_error


LANGUAGES = ("en", "tr", "de", "fr", "it")

LOCALE_DIR = (
    Path(__file__).resolve().parents[1]
    / "frontend"
    / "locales"
)


@pytest.fixture(scope="module", params=LANGUAGES)
def locale(request):
    language = request.param

    catalog = json.loads(
        (LOCALE_DIR / f"{language}.json").read_text(
            encoding="utf-8"
        )
    )

    return language, catalog


@pytest.mark.parametrize(
    "code, expected_key",
    [
        ("timeout", "error.timeout"),
        ("connection_error", "error.connection_error"),
        ("request_error", "error.request_error"),
        ("http_error", "error.http_error"),
        ("invalid_response", "error.invalid_response"),
        ("invalid_query_plan", "error.invalid_query_plan"),
        ("bad_request", "error.bad_request"),
        ("not_found", "error.not_found"),
        ("method_not_allowed", "error.method_not_allowed"),
        ("payload_too_large", "error.payload_too_large"),
        ("unsupported_media_type", "error.unsupported_media_type"),
        ("unprocessable_entity", "error.unprocessable_entity"),
        ("request_validation_error", "error.request_validation_error"),
        ("internal_server_error", "error.internal_server_error"),
        ("server_error", "error.server_error"),
    ],
)
def test_error_code_translation(locale, code, expected_key):
    language, catalog = locale

    detail = "Unexpected technical diagnostic."

    result = translate_api_error(
        code,
        detail,
        language=language,
    )

    assert result == catalog[expected_key]
    assert detail not in result


@pytest.mark.parametrize(
    "code, detail, expected_key",
    [
        (
            "bad_request",
            "Invalid filename.",
            "error.invalid_filename",
        ),
        (
            "bad_request",
            "File is empty.",
            "error.empty_file",
        ),
        (
            "bad_request",
            "Invalid Content-Length.",
            "error.invalid_content_length",
        ),
        (
            "payload_too_large",
            "File size exceeds limit.",
            "error.file_size_limit",
        ),
        (
            "payload_too_large",
            "Request size exceeds limit.",
            "error.request_size_limit",
        ),
        (
            "unprocessable_entity",
            "Invalid or unreadable dataset.",
            "error.invalid_dataset",
        ),
        (
            "unprocessable_entity",
            "Invalid query plan.",
            "error.query_plan_invalid",
        ),
    ],
)
def test_error_detail_translation(
    locale,
    code,
    detail,
    expected_key,
):
    language, catalog = locale

    result = translate_api_error(
        code,
        detail,
        language=language,
    )

    assert result == catalog[expected_key]


def test_unknown_error_uses_safe_fallback(locale):
    language, catalog = locale

    detail = "Sensitive internal diagnostic information."

    result = translate_api_error(
        "unknown_error",
        detail,
        language=language,
    )

    assert result == catalog["error.http_error"]
    assert detail not in result


def test_detail_requires_matching_error_code(locale):
    language, catalog = locale

    result = translate_api_error(
        "server_error",
        "File is empty.",
        language=language,
    )

    assert result == catalog["error.server_error"]
    assert result != catalog["error.empty_file"]


def test_default_language_is_english():
    result = translate_api_error(
        "bad_request",
        "File is empty.",
    )

    assert result == "File is empty."


def test_unsupported_language_falls_back_to_english():
    result = translate_api_error(
        "bad_request",
        "File is empty.",
        language="unsupported",
    )

    assert result == "File is empty."
