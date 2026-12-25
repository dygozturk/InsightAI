import json
from unittest.mock import Mock

import pytest
import requests

from frontend import api_client as api_module
from frontend.api_client import (
    APIClientError,
    InsightAPIClient,
    DEFAULT_API_URL,
    DEFAULT_TIMEOUT,
    HEALTH_TIMEOUT,
)


@pytest.fixture
def client():
    return InsightAPIClient(DEFAULT_API_URL)


@pytest.fixture
def mock_request(monkeypatch):
    request_mock = Mock()

    request_mock.return_value.status_code = 200
    request_mock.return_value.json.return_value = {
        "status": "healthy",
        "service": "InsightAI API",
    }

    monkeypatch.setattr(
        api_module.requests,
        "request",
        request_mock,
    )

    return request_mock


def test_api_client_error():
    error = APIClientError(
        "test_error",
        "Test detail.",
        422,
    )

    assert error.code == "test_error"
    assert error.detail == "Test detail."
    assert error.status_code == 422
    assert str(error) == "Test detail."


def test_api_client_error_default_status():
    error = APIClientError(
        "test_error",
        "Test detail.",
    )

    assert error.status_code is None


def test_default_base_url(monkeypatch):
    monkeypatch.delenv(
        "INSIGHTAI_API_URL",
        raising=False,
    )

    assert InsightAPIClient().base_url == DEFAULT_API_URL


def test_environment_base_url(monkeypatch):
    monkeypatch.setenv(
        "INSIGHTAI_API_URL",
        "http://backend:8000/",
    )

    assert (
        InsightAPIClient().base_url
        == "http://backend:8000"
    )


def test_explicit_base_url(monkeypatch):
    monkeypatch.setenv(
        "INSIGHTAI_API_URL",
        "http://backend:8000",
    )

    client = InsightAPIClient(
        "http://localhost:9000/"
    )

    assert client.base_url == "http://localhost:9000"


def test_get_health(client, mock_request):
    result = client.get_health()

    assert result == {
        "status": "healthy",
        "service": "InsightAI API",
    }

    mock_request.assert_called_once_with(
        "GET",
        f"{DEFAULT_API_URL}/health",
        timeout=HEALTH_TIMEOUT,
        allow_redirects=False,
    )


@pytest.mark.parametrize(
    "filename,expected_type",
    [
        ("sales.csv", "text/csv"),
        ("sales.CSV", "text/csv"),
        (
            "sales.xlsx",
            "application/vnd.openxmlformats-"
            "officedocument.spreadsheetml.sheet",
        ),
        ("sales.txt", "application/octet-stream"),
        ("sales", "application/octet-stream"),
    ],
)
def test_file_part(filename, expected_type):
    assert InsightAPIClient._file_part(
        filename,
        b"test data",
    ) == (
        filename,
        b"test data",
        expected_type,
    )


@pytest.mark.parametrize(
    "engine_args,expected_engine",
    [
        ((), "pandas"),
        (("pandas",), "pandas"),
        (("duckdb",), "duckdb"),
    ],
)
def test_analyze_dataset(
    client,
    mock_request,
    engine_args,
    expected_engine,
):
    report = {
        "sales_metrics": {
            "total_revenue": 26.0,
        },
    }

    mock_request.return_value.json.return_value = report

    result = client.analyze_dataset(
        "sales.csv",
        b"test data",
        *engine_args,
    )

    assert result == report

    mock_request.assert_called_once_with(
        "POST",
        f"{DEFAULT_API_URL}/analysis/upload",
        timeout=DEFAULT_TIMEOUT,
        allow_redirects=False,
        params={"engine": expected_engine},
        files={
            "file": (
                "sales.csv",
                b"test data",
                "text/csv",
            ),
        },
    )


def test_query_dataset(client, mock_request):
    plan = {
        "metric": "total_revenue",
        "group_by": "country",
        "sort_direction": "desc",
        "limit": 5,
    }

    query_result = {
        "columns": ["country", "total_revenue"],
        "rows": [
            {
                "country": "France",
                "total_revenue": 14.0,
            },
        ],
    }

    mock_request.return_value.json.return_value = (
        query_result
    )

    result = client.query_dataset(
        "sales.csv",
        b"test data",
        plan,
    )

    assert result == query_result

    mock_request.assert_called_once_with(
        "POST",
        f"{DEFAULT_API_URL}/analysis/query",
        timeout=DEFAULT_TIMEOUT,
        allow_redirects=False,
        files={
            "file": (
                "sales.csv",
                b"test data",
                "text/csv",
            ),
        },
        data={
            "plan": json.dumps(
                plan,
                allow_nan=False,
            ),
        },
    )


@pytest.mark.parametrize(
    "plan",
    [
        {"metric": float("nan")},
        {"metric": float("inf")},
        {"metric": {"invalid"}},
    ],
)
def test_invalid_query_serialization(
    client,
    mock_request,
    plan,
):
    with pytest.raises(APIClientError) as exc:
        client.query_dataset(
            "sales.csv",
            b"test data",
            plan,
        )

    assert exc.value.code == "invalid_query_plan"
    assert exc.value.status_code is None

    mock_request.assert_not_called()


@pytest.mark.parametrize(
    "exception_type,expected_code,expected_detail",
    [
        (
            requests.exceptions.Timeout,
            "timeout",
            "The API request timed out.",
        ),
        (
            requests.exceptions.ConnectionError,
            "connection_error",
            "Unable to connect to the InsightAI API.",
        ),
        (
            requests.exceptions.RequestException,
            "request_error",
            "The API request failed.",
        ),
    ],
)
def test_request_exceptions(
    client,
    mock_request,
    exception_type,
    expected_code,
    expected_detail,
):
    original_error = exception_type("Test failure")

    mock_request.side_effect = original_error

    with pytest.raises(APIClientError) as exc:
        client.get_health()

    assert exc.value.code == expected_code
    assert exc.value.detail == expected_detail
    assert exc.value.status_code is None
    assert exc.value.__cause__ is original_error


@pytest.mark.parametrize(
    "status_code,payload,expected_code,expected_detail",
    [
        (
            422,
            {
                "code": "unprocessable_entity",
                "detail": "Invalid query plan.",
            },
            "unprocessable_entity",
            "Invalid query plan.",
        ),
        (
            413,
            {
                "code": "payload_too_large",
                "detail": "Request size exceeds limit.",
            },
            "payload_too_large",
            "Request size exceeds limit.",
        ),
        (
            500,
            {},
            "http_error",
            "The API returned an error.",
        ),
        (
            400,
            {"code": 123, "detail": []},
            "http_error",
            "The API returned an error.",
        ),
        (
            400,
            {"code": "custom_error"},
            "custom_error",
            "The API returned an error.",
        ),
        (
            400,
            {"detail": "Custom detail."},
            "http_error",
            "Custom detail.",
        ),
        (
            502,
            [],
            "http_error",
            "The API returned an error.",
        ),
        (
            302,
            None,
            "http_error",
            "The API returned an error.",
        ),
    ],
)
def test_http_errors(
    client,
    mock_request,
    status_code,
    payload,
    expected_code,
    expected_detail,
):
    mock_request.return_value.status_code = status_code
    mock_request.return_value.json.return_value = payload

    with pytest.raises(APIClientError) as exc:
        client.get_health()

    assert exc.value.code == expected_code
    assert exc.value.detail == expected_detail
    assert exc.value.status_code == status_code


@pytest.mark.parametrize(
    "payload",
    [None, [], "invalid", 123],
)
def test_invalid_response_type(
    client,
    mock_request,
    payload,
):
    mock_request.return_value.json.return_value = payload

    with pytest.raises(APIClientError) as exc:
        client.get_health()

    assert exc.value.code == "invalid_response"
    assert exc.value.status_code == 200


@pytest.mark.parametrize(
    "status_code,expected_code",
    [
        (200, "invalid_response"),
        (502, "http_error"),
    ],
)
def test_invalid_json_response(
    client,
    mock_request,
    status_code,
    expected_code,
):
    mock_request.return_value.status_code = status_code

    mock_request.return_value.json.side_effect = (
        ValueError("Invalid JSON")
    )

    with pytest.raises(APIClientError) as exc:
        client.get_health()

    assert exc.value.code == expected_code
    assert exc.value.status_code == status_code
