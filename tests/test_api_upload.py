from io import BytesIO

import pandas as pd
import pytest

from fastapi import HTTPException, UploadFile
from fastapi.testclient import TestClient

from backend.api.main import app
from backend.api.routers import analysis as analysis_module


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def sample_csv():
    return (
        "Invoice,StockCode,Description,Quantity,"
        "InvoiceDate,Price,Customer ID,Country\n"
        "001,85048,Kalem,2,2009-12-01,3.50,"
        "101,United Kingdom\n"
        "001,22041,Defter,1,2009-12-01,5.00,"
        "101,United Kingdom\n"
        "002,85048,Kalem,4,2009-12-02,3.50,"
        "102,France\n"
    ).encode("utf-8")


@pytest.fixture
def sample_excel(sample_csv):
    df = pd.read_csv(
        BytesIO(sample_csv),
        dtype={
            "Invoice": str,
            "StockCode": str,
            "Customer ID": str,
        },
    )

    buffer = BytesIO()

    df.to_excel(
        buffer,
        index=False,
        engine="openpyxl",
    )

    return buffer.getvalue()


@pytest.mark.parametrize(
    "extension",
    ["csv", "xlsx", "CSV"],
)
def test_upload_valid_dataset(
    client,
    sample_csv,
    sample_excel,
    extension,
):
    content = (
        sample_excel
        if extension == "xlsx"
        else sample_csv
    )

    filename = f"sample.{extension}"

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

    assert response.status_code == 200

    assert response.headers[
        "content-type"
    ].startswith("application/json")

    result = response.json()

    assert set(result) == {
        "metadata",
        "quality_metrics",
        "cleaning_metrics",
        "sales_metrics",
    }

    assert result["metadata"]["source"] == filename
    assert result["metadata"]["sample_size"] == 3
    assert result["quality_metrics"]["total_rows"] == 3
    assert result["cleaning_metrics"]["cleaned_rows"] == 3
    assert result["cleaning_metrics"]["retention_rate"] == 100

    sales = result["sales_metrics"]

    assert sales["total_revenue"] == pytest.approx(26)
    assert sales["average_order_value"] == pytest.approx(13)
    assert sales["total_orders"] == 2
    assert sales["total_units_sold"] == 7
    assert sales["total_customers"] == 2


def test_upload_missing_file(client):
    response = client.post(
        "/analysis/upload"
    )

    assert response.status_code == 422


def test_upload_empty_file(client):
    response = client.post(
        "/analysis/upload",
        files={
            "file": (
                "empty.csv",
                b"",
                "text/csv",
            )
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "File is empty."


def test_upload_unsupported_format(client):
    response = client.post(
        "/analysis/upload",
        files={
            "file": (
                "sample.txt",
                b"test data",
                "text/plain",
            )
        },
    )

    assert response.status_code == 415

    assert (
        response.json()["detail"]
        == "Unsupported file format."
    )


@pytest.mark.parametrize(
    "filename,content",
    [
        ("invalid.csv", b"Unknown,Column\n1,2\n"),
        ("corrupted.xlsx", b"invalid excel content"),
    ],
)
def test_upload_invalid_dataset(
    client,
    filename,
    content,
):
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

    assert response.status_code == 422

    assert (
        response.json()["detail"]
        == "Invalid or unreadable dataset."
    )


def test_upload_file_size_limit(
    client,
    sample_csv,
    monkeypatch,
):
    monkeypatch.setattr(
        analysis_module,
        "MAX_FILE_SIZE_BYTES",
        10,
    )

    response = client.post(
        "/analysis/upload",
        files={
            "file": (
                "sample.csv",
                sample_csv,
                "text/csv",
            )
        },
    )

    assert response.status_code == 413

    assert (
        response.json()["detail"]
        == "File size exceeds limit."
    )


def test_upload_invalid_method(client):
    response = client.get(
        "/analysis/upload"
    )

    assert response.status_code == 405

@pytest.mark.parametrize(
    "filename",
    [
        None,
        "",
        "   ",
        "../sample.csv",
        r"..\sample.csv",
        "C:sample.csv",
        "bad\nname.csv",
    ],
)
def test_upload_invalid_filename(filename):
    with BytesIO(b"sample data") as stream:
        upload = UploadFile(
            filename=filename,
            file=stream,
        )

        with pytest.raises(HTTPException) as exc_info:
            analysis_module.upload_analysis(upload)

        assert exc_info.value.status_code == 400
        assert (
            exc_info.value.detail
            == "Invalid filename."
        )

def test_upload_chunk_size_limit(monkeypatch):
    monkeypatch.setattr(
        analysis_module,
        "MAX_FILE_SIZE_BYTES",
        8,
    )

    monkeypatch.setattr(
        analysis_module,
        "CHUNK_SIZE",
        4,
    )

    with BytesIO(b"123456789") as stream:
        upload = UploadFile(
            filename="sample.csv",
            file=stream,
            size=None,
        )

        with pytest.raises(HTTPException) as exc_info:
            analysis_module.upload_analysis(upload)

        assert exc_info.value.status_code == 413

        assert (
            exc_info.value.detail
            == "File size exceeds limit."
        )


def test_upload_exact_size_limit(
    sample_csv,
    monkeypatch,
):
    monkeypatch.setattr(
        analysis_module,
        "MAX_FILE_SIZE_BYTES",
        len(sample_csv),
    )

    monkeypatch.setattr(
        analysis_module,
        "CHUNK_SIZE",
        16,
    )

    with BytesIO(sample_csv) as stream:
        upload = UploadFile(
            filename="sample.csv",
            file=stream,
            size=None,
        )

        result = analysis_module.upload_analysis(upload)

    assert result["metadata"]["sample_size"] == 3

    assert result["sales_metrics"][
        "total_revenue"
    ] == pytest.approx(26)

@pytest.mark.parametrize(
    "scenario",
    ["success", "invalid", "unexpected"],
)
def test_upload_temporary_file_cleanup(
    sample_csv,
    monkeypatch,
    scenario,
):
    captured_paths = []

    original_analyze_file = analysis_module.analyze_file

    def tracked_analyze_file(file_path):
        captured_paths.append(file_path)

        assert file_path.exists()
        assert file_path.is_file()

        if scenario == "invalid":
            raise ValueError("Invalid dataset")

        if scenario == "unexpected":
            raise RuntimeError("Unexpected failure")

        return original_analyze_file(file_path)

    monkeypatch.setattr(
        analysis_module,
        "analyze_file",
        tracked_analyze_file,
    )

    with BytesIO(sample_csv) as stream:
        upload = UploadFile(
            filename="sample.csv",
            file=stream,
        )

        if scenario == "success":
            result = analysis_module.upload_analysis(
                upload
            )

            assert result["sales_metrics"][
                "total_revenue"
            ] == pytest.approx(26)

        elif scenario == "invalid":
            with pytest.raises(HTTPException) as exc_info:
                analysis_module.upload_analysis(upload)

            assert exc_info.value.status_code == 422

        else:
            with pytest.raises(
                RuntimeError,
                match="Unexpected failure",
            ):
                analysis_module.upload_analysis(upload)

    assert len(captured_paths) == 1

    temp_path = captured_paths[0]

    assert not temp_path.exists()
    assert not temp_path.parent.exists()

def test_upload_response_schema(client):
    response = client.get("/openapi.json")

    assert response.status_code == 200

    schema = response.json()

    upload_operation = schema["paths"][
        "/analysis/upload"
    ]["post"]

    response_schema = upload_operation["responses"][
        "200"
    ]["content"]["application/json"]["schema"]

    assert response_schema["$ref"] == (
        "#/components/schemas/AnalysisResponse"
    )

    components = schema["components"]["schemas"]

    analysis_schema = components["AnalysisResponse"]

    assert set(analysis_schema["required"]) == {
        "metadata",
        "quality_metrics",
        "cleaning_metrics",
        "sales_metrics",
    }

    for model_name in [
        "AnalysisResponse",
        "ReportMetadata",
        "QualityMetrics",
        "CleaningMetrics",
    ]:
        assert (
            components[model_name]["additionalProperties"]
            is False
        )
