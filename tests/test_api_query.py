import json
from io import BytesIO

import pandas as pd
import pytest

from fastapi import HTTPException, UploadFile
from fastapi.testclient import TestClient

from backend.api.main import app
from backend.api import middleware as middleware_module
from backend.api.routers import analysis as analysis_module

from backend.query_plan import QueryPlan


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def sample_csv():
    return (
        "Invoice,StockCode,Description,Quantity,"
        "InvoiceDate,Price,Customer ID,Country\n"
        "001,85048,Kalem,2,2009-12-01,3.5,101,Turkey\n"
        "001,22041,Defter,1,2009-12-01,5.0,101,Turkey\n"
        "002,85048,Kalem,4,2009-12-02,3.5,102,France\n"
    ).encode("utf-8")


def post_query(
    client,
    content,
    plan,
    filename="sample.csv",
    content_type="text/csv",
):
    return client.post(
        "/analysis/query",
        files={
            "file": (
                filename,
                content,
                content_type,
            ),
        },
        data={
            "plan": (
                plan
                if isinstance(plan, str)
                else json.dumps(plan)
            ),
        },
    )


def test_query_upload_grouped(
    client,
    sample_csv,
):
    response = post_query(
        client,
        sample_csv,
        {
            "metric": "total_revenue",
            "group_by": "country",
        },
    )

    assert response.status_code == 200

    result = response.json()

    assert result["metadata"] == {
        "source": "sample.csv",
        "raw_rows": 3,
        "cleaned_rows": 3,
        "result_rows": 2,
    }

    assert result["columns"] == [
        "country",
        "total_revenue",
    ]

    assert result["rows"] == [
        {"country": "France", "total_revenue": 14},
        {"country": "Turkey", "total_revenue": 12},
    ]


def test_query_upload_filtered(
    client,
    sample_csv,
):
    response = post_query(
        client,
        sample_csv,
        {
            "metric": "total_revenue",
            "filters": {"country": "Turkey"},
        },
    )

    assert response.status_code == 200

    assert response.json()["rows"] == [
        {"total_revenue": 12}
    ]


def test_query_upload_sort_and_limit(
    client,
    sample_csv,
):
    response = post_query(
        client,
        sample_csv,
        {
            "metric": "total_revenue",
            "group_by": "country",
            "sort_direction": "asc",
            "limit": 1,
        },
    )

    assert response.status_code == 200

    assert response.json()["rows"] == [
        {"country": "Turkey", "total_revenue": 12}
    ]


def test_query_upload_empty_result(
    client,
    sample_csv,
):
    response = post_query(
        client,
        sample_csv,
        {
            "metric": "row_count",
            "group_by": "country",
            "filters": {"country": "Unknown"},
        },
    )

    assert response.status_code == 200

    result = response.json()

    assert result["rows"] == []

    assert result["metadata"]["result_rows"] == 0


def test_query_upload_parameterized_filter(
    client,
    sample_csv,
):
    response = post_query(
        client,
        sample_csv,
        {
            "metric": "row_count",
            "filters": {
                "country": "Turkey' OR 1=1 --"
            },
        },
    )

    assert response.status_code == 200

    assert response.json()["rows"] == [
        {"row_count": 0}
    ]


def test_query_upload_excel(
    client,
    sample_csv,
):
    dataframe = pd.read_csv(
        BytesIO(sample_csv),
        dtype=str,
    )

    buffer = BytesIO()

    dataframe.to_excel(
        buffer,
        index=False,
    )

    response = post_query(
        client,
        buffer.getvalue(),
        {"metric": "total_revenue"},
        filename="sample.xlsx",
        content_type=(
            "application/vnd.openxmlformats-"
            "officedocument.spreadsheetml.sheet"
        ),
    )

    assert response.status_code == 200

    result = response.json()

    assert result["metadata"]["source"] == "sample.xlsx"

    assert result["rows"] == [
        {"total_revenue": 26}
    ]


@pytest.mark.parametrize(
    "plan",
    [
        "{invalid",
        {"metric": "unknown"},
        {"metric": "row_count", "group_by": "invalid"},
        {
            "metric": "row_count",
            "sort_direction": "invalid",
        },
        {"metric": "row_count", "limit": 0},
        {"metric": "row_count", "limit": "10"},
        {"metric": "row_count", "sql": "SELECT 1"},
        {
            "metric": "row_count",
            "filters": {"unknown": "value"},
        },
        "[]",
        "null",
    ],
)
def test_query_upload_invalid_plan(
    client,
    sample_csv,
    plan,
):
    response = post_query(
        client,
        sample_csv,
        plan,
    )

    assert response.status_code == 422

    assert response.json() == {
        "code": "unprocessable_entity",
        "detail": "Invalid query plan.",
    }


def test_query_upload_missing_plan(
    client,
    sample_csv,
):
    response = client.post(
        "/analysis/query",
        files={
            "file": (
                "sample.csv",
                sample_csv,
                "text/csv",
            )
        },
    )

    assert response.status_code == 422


def test_query_upload_missing_file(
    client,
):
    response = client.post(
        "/analysis/query",
        data={
            "plan": json.dumps(
                {"metric": "row_count"}
            )
        },
    )

    assert response.status_code == 422


def test_query_upload_plan_length_limit(
    client,
    sample_csv,
):
    plan = (
        json.dumps({"metric": "row_count"})
        + " " * 8193
    )

    response = post_query(
        client,
        sample_csv,
        plan,
    )

    assert response.status_code == 422


@pytest.mark.parametrize(
    "scenario,status_code,detail",
    [
        ("filename", 400, "Invalid filename."),
        ("extension", 415, "Unsupported file format."),
        ("empty", 400, "File is empty."),
        (
            "dataset",
            422,
            "Invalid or unreadable dataset.",
        ),
    ],
)
def test_query_upload_invalid_file(
    client,
    sample_csv,
    scenario,
    status_code,
    detail,
):
    filename = "sample.csv"

    content = sample_csv

    if scenario == "filename":
        filename = "bad:name.csv"
    elif scenario == "extension":
        filename = "sample.txt"
    elif scenario == "empty":
        content = b""
    else:
        content = b"invalid_column\n1\n"

    response = post_query(
        client,
        content,
        {"metric": "row_count"},
        filename=filename,
    )

    assert response.status_code == status_code

    assert response.json()["detail"] == detail


def test_query_upload_within_request_limit(
    client,
    sample_csv,
    monkeypatch,
):
    monkeypatch.setattr(
        middleware_module,
        "MAX_REQUEST_SIZE_BYTES",
        4096,
    )

    response = post_query(
        client,
        sample_csv,
        {"metric": "row_count"},
    )

    assert response.status_code == 200

    assert response.json()["rows"] == [
        {"row_count": 3}
    ]


def test_query_upload_file_size_limit(
    client,
    sample_csv,
    monkeypatch,
):
    monkeypatch.setattr(
        analysis_module,
        "MAX_FILE_SIZE_BYTES",
        100,
    )

    response = post_query(
        client,
        sample_csv,
        {"metric": "row_count"},
    )

    assert response.status_code == 413

    assert response.json()["detail"] == (
        "File size exceeds limit."
    )


def test_query_invalid_plan_before_temporary_file(
    client,
    sample_csv,
    monkeypatch,
):
    def unexpected_directory(*args, **kwargs):
        pytest.fail(
            "Invalid query plan must not create a temporary directory."
        )

    monkeypatch.setattr(
        analysis_module,
        "TemporaryDirectory",
        unexpected_directory,
    )

    response = post_query(
        client,
        sample_csv,
        {"metric": "invalid"},
    )

    assert response.status_code == 422


@pytest.mark.parametrize(
    "scenario",
    ["success", "invalid", "unexpected"],
)
def test_query_upload_temporary_cleanup(
    sample_csv,
    monkeypatch,
    scenario,
):
    captured_paths = []

    original = analysis_module.query_file

    def tracked_query_file(
        file_path,
        plan,
    ):
        captured_paths.append(file_path)

        assert file_path.is_file()

        assert isinstance(plan, QueryPlan)

        if scenario == "invalid":
            raise ValueError("Invalid dataset")

        if scenario == "unexpected":
            raise RuntimeError("Unexpected failure")

        return original(file_path, plan)

    monkeypatch.setattr(
        analysis_module,
        "query_file",
        tracked_query_file,
    )

    plan = json.dumps(
        {"metric": "row_count"}
    )

    with BytesIO(sample_csv) as stream:
        upload = UploadFile(
            filename="sample.csv",
            file=stream,
        )

        if scenario == "success":
            result = analysis_module.upload_query(
                upload,
                plan,
            )

            assert result["rows"] == [
                {"row_count": 3}
            ]

        elif scenario == "invalid":
            with pytest.raises(HTTPException) as exc_info:
                analysis_module.upload_query(
                    upload,
                    plan,
                )

            assert exc_info.value.status_code == 422

        else:
            with pytest.raises(
                RuntimeError,
                match="Unexpected failure",
            ):
                analysis_module.upload_query(
                    upload,
                    plan,
                )

    assert len(captured_paths) == 1

    assert not captured_paths[0].exists()

    assert not captured_paths[0].parent.exists()


def test_query_upload_unexpected_failure(
    sample_csv,
    monkeypatch,
):
    def failing_query(*args, **kwargs):
        raise RuntimeError("Private backend failure")

    monkeypatch.setattr(
        analysis_module,
        "query_file",
        failing_query,
    )

    with TestClient(
        app,
        raise_server_exceptions=False,
    ) as client:
        response = post_query(
            client,
            sample_csv,
            {"metric": "row_count"},
        )

    assert response.status_code == 500

    assert "Private backend failure" not in response.text


def test_query_upload_response_validation(
    sample_csv,
    monkeypatch,
):
    def invalid_response(file_path, plan):
        return {
            "metadata": {
                "source": "dataset.csv",
                "raw_rows": 3,
                "cleaned_rows": 3,
                "result_rows": 2,
            },
            "query_plan": plan.model_dump(
                mode="json"
            ),
            "columns": ["row_count"],
            "rows": [{"row_count": 3}],
        }

    monkeypatch.setattr(
        analysis_module,
        "query_file",
        invalid_response,
    )

    with TestClient(
        app,
        raise_server_exceptions=False,
    ) as client:
        response = post_query(
            client,
            sample_csv,
            {"metric": "row_count"},
        )

    assert response.status_code == 500


def test_query_upload_openapi():
    schema = app.openapi()

    operation = schema["paths"][
        "/analysis/query"
    ]["post"]

    request_schema = operation["requestBody"][
        "content"
    ]["multipart/form-data"]["schema"]

    schema_name = request_schema["$ref"].split(
        "/"
    )[-1]

    body = schema["components"]["schemas"][
        schema_name
    ]

    assert set(body["required"]) == {
        "file",
        "plan",
    }

    assert body["properties"]["plan"]["type"] == (
        "string"
    )

    assert body["properties"]["plan"]["maxLength"] == 8192

    assert {
        "200", "400", "413", "415", "422"
    }.issubset(operation["responses"])

    response_schema = operation["responses"][
        "200"
    ]["content"]["application/json"]["schema"]

    assert response_schema["$ref"] == (
        "#/components/schemas/QueryResponse"
    )


def test_query_non_post_request_bypasses_limit(
    client,
    monkeypatch,
):
    monkeypatch.setattr(
        middleware_module,
        "MAX_REQUEST_SIZE_BYTES",
        0,
    )

    response = client.get("/analysis/query")

    assert response.status_code == 405
