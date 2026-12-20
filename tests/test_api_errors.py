import pytest

from backend.api.errors import http_exception_handler
from backend.api.main import app
from backend.api.routers import analysis as analysis_module
from backend.api.schemas import ErrorResponse

from pydantic import ValidationError

from fastapi.testclient import TestClient
from fastapi import FastAPI

from starlette.exceptions import HTTPException





def test_valid_error_response():
    result = ErrorResponse(
        code="not_found",
        detail="Resource not found.",
    )

    assert result.model_dump() == {
        "code": "not_found",
        "detail": "Resource not found.",
    }


@pytest.mark.parametrize(
    "field",
    ["code", "detail"],
)
def test_error_response_missing_field(field):
    payload = {
        "code": "not_found",
        "detail": "Resource not found.",
    }

    del payload[field]

    with pytest.raises(ValidationError) as exc_info:
        ErrorResponse.model_validate(payload)

    error = exc_info.value.errors()[0]

    assert error["loc"] == (field,)
    assert error["type"] == "missing"


@pytest.mark.parametrize(
    "field",
    ["code", "detail"],
)
def test_error_response_empty_field(field):
    payload = {
        "code": "not_found",
        "detail": "Resource not found.",
    }

    payload[field] = ""

    with pytest.raises(ValidationError) as exc_info:
        ErrorResponse.model_validate(payload)

    error = exc_info.value.errors()[0]

    assert error["loc"] == (field,)
    assert error["type"] == "string_too_short"


def test_error_response_extra_field():
    payload = {
        "code": "not_found",
        "detail": "Resource not found.",
        "unexpected": "value",
    }

    with pytest.raises(ValidationError) as exc_info:
        ErrorResponse.model_validate(payload)

    error = exc_info.value.errors()[0]

    assert error["loc"] == ("unexpected",)
    assert error["type"] == "extra_forbidden"

@pytest.mark.parametrize(
    "method,path,status_code,error_code,detail",
    [
        (
            "GET",
            "/unknown-endpoint",
            404,
            "not_found",
            "Not Found",
        ),
        (
            "POST",
            "/health",
            405,
            "method_not_allowed",
            "Method Not Allowed",
        ),
    ],
)
def test_standard_http_error_response(
    method,
    path,
    status_code,
    error_code,
    detail,
):
    with TestClient(app) as client:
        response = client.request(method, path)

    assert response.status_code == status_code

    assert response.json() == {
        "code": error_code,
        "detail": detail,
    }

    if status_code == 405:
        assert "GET" in response.headers["allow"]

@pytest.mark.parametrize(
    "filename,content,status_code,error_code,detail",
    [
        (
            "empty.csv",
            b"",
            400,
            "bad_request",
            "File is empty.",
        ),
        (
            "sample.txt",
            b"example",
            415,
            "unsupported_media_type",
            "Unsupported file format.",
        ),
        (
            "invalid.csv",
            b"Unknown,Column\n1,2\n",
            422,
            "unprocessable_entity",
            "Invalid or unreadable dataset.",
        ),
    ],
)
def test_upload_standard_error_response(
    filename,
    content,
    status_code,
    error_code,
    detail,
):
    with TestClient(app) as client:
        response = client.post(
            "/analysis/upload",
            files={
                "file": (
                    filename,
                    content,
                    "application/octet-stream",
                )
            },
        )

    assert response.status_code == status_code

    assert response.json() == {
        "code": error_code,
        "detail": detail,
    }

def test_upload_size_standard_error_response(
    monkeypatch,
):
    monkeypatch.setattr(
        analysis_module,
        "MAX_FILE_SIZE_BYTES",
        5,
    )

    with TestClient(app) as client:
        response = client.post(
            "/analysis/upload",
            files={
                "file": (
                    "sample.csv",
                    b"123456",
                    "text/csv",
                )
            },
        )

    assert response.status_code == 413

    assert response.json() == {
        "code": "payload_too_large",
        "detail": "File size exceeds limit.",
    }

@pytest.mark.parametrize(
    "detail,expected_detail",
    [
        ("Custom error", "Custom error"),
        ("", "HTTP request failed."),
        ("   ", "HTTP request failed."),
        ({"message": "Example"}, "HTTP request failed."),
    ],
)
def test_http_exception_handler_fallback(
    detail,
    expected_detail,
):
    test_app = FastAPI()

    test_app.add_exception_handler(
        HTTPException,
        http_exception_handler,
    )

    @test_app.get("/example")
    def raise_test_error():
        raise HTTPException(
            status_code=418,
            detail=detail,
        )

    with TestClient(test_app) as client:
        response = client.get("/example")

    assert response.status_code == 418

    assert response.json() == {
        "code": "http_error",
        "detail": expected_detail,
    }

@pytest.mark.parametrize(
    "request_kwargs",
    [
        pytest.param(
            {},
            id="missing-file",
        ),
        pytest.param(
            {"data": {"file": "not-a-file"}},
            id="invalid-file-type",
        ),
        pytest.param(
            {
                "files": {
                    "wrong_field": (
                        "sample.csv",
                        b"example",
                        "text/csv",
                    )
                }
            },
            id="incorrect-field-name",
        ),
    ],
)
def test_request_validation_standard_error(
    request_kwargs,
):
    with TestClient(app) as client:
        response = client.post(
            "/analysis/upload",
            **request_kwargs,
        )

    assert response.status_code == 422

    assert response.headers[
        "content-type"
    ].startswith("application/json")

    assert response.json() == {
        "code": "request_validation_error",
        "detail": "Request validation failed.",
    }

@pytest.mark.parametrize(
    "scenario",
    ["unexpected_exception", "invalid_response"],
)
def test_internal_server_error_response(
    monkeypatch,
    caplog,
    scenario,
):
    def faulty_analyze_file(file_path):
        if scenario == "unexpected_exception":
            raise RuntimeError("Private internal information")

        return {
            "metadata": {
                "source": "sample.csv",
            }
        }

    monkeypatch.setattr(
        analysis_module,
        "analyze_file",
        faulty_analyze_file,
    )

    with TestClient(
        app,
        raise_server_exceptions=False,
    ) as client:
        response = client.post(
            "/analysis/upload",
            files={
                "file": (
                    "sample.csv",
                    b"example data",
                    "text/csv",
                )
            },
        )

    assert response.status_code == 500

    assert response.json() == {
        "code": "internal_server_error",
        "detail": "Internal server error.",
    }

    assert "Private internal information" not in response.text
    assert "Unhandled API exception" in caplog.text

@pytest.mark.parametrize(
    "status_code,error_code,detail",
    [
        (500, "internal_server_error", "Internal server error."),
        (503, "server_error", "Server error."),
    ],
)
def test_explicit_server_http_errors(
    status_code,
    error_code,
    detail,
):
    test_app = FastAPI()

    test_app.add_exception_handler(
        HTTPException,
        http_exception_handler,
    )

    @test_app.get("/example")
    def raise_server_error():
        raise HTTPException(
            status_code=status_code,
            detail="Private internal information",
        )

    with TestClient(test_app) as client:
        response = client.get("/example")

    assert response.status_code == status_code

    assert response.json() == {
        "code": error_code,
        "detail": detail,
    }

def test_error_response_openapi_schema():
    with TestClient(app) as client:
        response = client.get("/openapi.json")

    assert response.status_code == 200

    schema = response.json()

    error_schema = schema["components"]["schemas"][
        "ErrorResponse"
    ]

    assert set(error_schema["required"]) == {
        "code",
        "detail",
    }

    assert error_schema["additionalProperties"] is False


@pytest.mark.parametrize(
    "status_code",
    ["400", "413", "415", "422", "500"],
)
def test_upload_openapi_error_responses(
    status_code,
):
    with TestClient(app) as client:
        response = client.get("/openapi.json")

    assert response.status_code == 200

    schema = response.json()

    responses = schema["paths"]["/analysis/upload"][
        "post"
    ]["responses"]

    error_schema = responses[status_code]["content"][
        "application/json"
    ]["schema"]

    assert error_schema["$ref"] == (
        "#/components/schemas/ErrorResponse"
    )


def test_health_openapi_server_error():
    with TestClient(app) as client:
        response = client.get("/openapi.json")

    schema = response.json()

    error_schema = schema["paths"]["/health"]["get"][
        "responses"
    ]["500"]["content"]["application/json"]["schema"]

    assert error_schema["$ref"] == (
        "#/components/schemas/ErrorResponse"
    )
