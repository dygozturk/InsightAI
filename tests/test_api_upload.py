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

    def tracked_analyze_file(
        file_path,
        *,
        engine: str = "pandas",
    ):
        captured_paths.append(file_path)

        assert file_path.exists()
        assert file_path.is_file()

        if scenario == "invalid":
            raise ValueError("Invalid dataset")

        if scenario == "unexpected":
            raise RuntimeError("Unexpected failure")

        return original_analyze_file(
            file_path,
            engine=engine,
        )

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

@pytest.mark.parametrize("extension", ["csv", "xlsx"])
def test_upload_dataset_without_sales(
    client,
    extension,
):
    csv_content = (
        "Invoice,StockCode,Description,Quantity,"
        "InvoiceDate,Price,Customer ID,Country\n"
        "C001,85048,Kalem,-2,2009-12-01,3.50,"
        "101,United Kingdom\n"
        "C002,22041,Defter,-1,2009-12-02,5.00,"
        "102,France\n"
    ).encode("utf-8")

    if extension == "xlsx":
        df = pd.read_csv(
            BytesIO(csv_content),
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

        content = buffer.getvalue()

    else:
        content = csv_content

    filename = f"cancellations.{extension}"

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

    result = response.json()

    assert result["metadata"]["source"] == filename
    assert result["metadata"]["sample_size"] == 2

    assert result["quality_metrics"]["total_rows"] == 2

    cleaning = result["cleaning_metrics"]

    assert cleaning["raw_rows"] == 2
    assert cleaning["cleaned_rows"] == 0
    assert cleaning["removed_rows"] == 2
    assert cleaning["retention_rate"] == 0

    sales = result["sales_metrics"]

    assert sales["total_revenue"] == 0
    assert sales["total_orders"] == 0
    assert sales["total_units_sold"] == 0
    assert sales["total_customers"] == 0
    assert sales["average_order_value"] == 0

    assert sales["top_selling_products"] == []
    assert sales["top_revenue_products"] == []
    assert sales["daily_revenue"] == []
    assert sales["monthly_revenue"] == []
    assert sales["monthly_revenue_growth"] == []

    coverage = sales["time_series_coverage"]

    assert coverage["start_date"] is None
    assert coverage["end_date"] is None
    assert coverage["observed_months"] == 0
    assert coverage["monthly_coverage_rate"] == 0

def test_upload_header_only_dataset(client):
    content = (
        "Invoice,StockCode,Description,Quantity,"
        "InvoiceDate,Price,Customer ID,Country\n"
    ).encode("utf-8")

    response = client.post(
        "/analysis/upload",
        files={
            "file": (
                "header_only.csv",
                content,
                "text/csv",
            )
        },
    )

    assert response.status_code == 422

    assert (
        response.json()["detail"]
        == "Invalid or unreadable dataset."
    )

@pytest.mark.parametrize(
    "start_date,end_date,first_price,second_price,"
    "missing_months,partial_months,coverage_rate,"
    "growth_rate,growth_status,is_comparable",
    [
        pytest.param(
            "2009-12-01", "2010-02-28",
            10, 20,
            ["2010-01"], [], 66.67,
            None, "missing_previous_month", False,
            id="missing-month",
        ),
        pytest.param(
            "2009-12-15", "2010-01-10",
            10, 20,
            [], ["2009-12", "2010-01"], 100,
            100, "partial_period", False,
            id="partial-period",
        ),
        pytest.param(
            "2009-12-01", "2010-01-31",
            20, 10,
            [], [], 100,
            -50, "comparable", True,
            id="comparable-decline",
        ),
    ],
)
def test_upload_time_series_scenarios(
    client,
    start_date,
    end_date,
    first_price,
    second_price,
    missing_months,
    partial_months,
    coverage_rate,
    growth_rate,
    growth_status,
    is_comparable,
):
    content = (
        "Invoice,StockCode,Description,Quantity,"
        "InvoiceDate,Price,Customer ID,Country\n"
        f"001,85048,Kalem,1,{start_date},{first_price},"
        "101,United Kingdom\n"
        f"002,85048,Kalem,1,{end_date},{second_price},"
        "102,France\n"
    ).encode("utf-8")

    response = client.post(
        "/analysis/upload",
        files={
            "file": (
                "time_series.csv",
                content,
                "text/csv",
            )
        },
    )

    assert response.status_code == 200

    sales = response.json()["sales_metrics"]

    assert sales["total_revenue"] == pytest.approx(
        first_price + second_price
    )

    coverage = sales["time_series_coverage"]

    assert coverage["start_date"] == start_date
    assert coverage["end_date"] == end_date
    assert coverage["observed_months"] == 2
    assert coverage["expected_months"] == 2 + len(missing_months)
    assert coverage["missing_months"] == missing_months
    assert coverage["missing_month_count"] == len(missing_months)
    assert coverage["partial_months"] == partial_months
    assert coverage["partial_month_count"] == len(partial_months)

    assert coverage["monthly_coverage_rate"] == pytest.approx(
        coverage_rate
    )

    growth = sales["monthly_revenue_growth"]

    assert len(growth) == 2

    assert growth[0]["GrowthRate"] is None
    assert growth[0]["GrowthStatus"] == "no_previous_month"
    assert growth[0]["IsComparable"] is False

    assert growth[1]["GrowthRate"] == growth_rate
    assert growth[1]["GrowthStatus"] == growth_status
    assert growth[1]["IsComparable"] is is_comparable

def test_upload_mixed_transactions(client):
    content = (
        "Invoice,StockCode,Description,Quantity,"
        "InvoiceDate,Price,Customer ID,Country\n"
        "001,85048,Kalem,2,2009-12-01,3.50,"
        "101,United Kingdom\n"
        "001,85048,Kalem,2,2009-12-01,3.50,"
        "101,United Kingdom\n"
        "002,22041,Defter,1,2009-12-02,5.00,"
        "102,France\n"
        "C003,85048,Kalem,-1,2009-12-02,3.50,"
        "101,United Kingdom\n"
    ).encode("utf-8")

    response = client.post(
        "/analysis/upload",
        files={
            "file": (
                "mixed_transactions.csv",
                content,
                "text/csv",
            )
        },
    )

    assert response.status_code == 200

    result = response.json()

    quality = result["quality_metrics"]

    assert quality["total_rows"] == 4
    assert quality["duplicate_rows"] == 1

    cleaning = result["cleaning_metrics"]

    assert cleaning["raw_rows"] == 4
    assert cleaning["cleaned_rows"] == 2
    assert cleaning["removed_rows"] == 2
    assert cleaning["retention_rate"] == 50
    assert cleaning["remaining_duplicates"] == 0

    sales = result["sales_metrics"]

    assert sales["total_revenue"] == pytest.approx(12)
    assert sales["total_orders"] == 2
    assert sales["total_units_sold"] == 3
    assert sales["total_customers"] == 2
    assert sales["average_order_value"] == pytest.approx(6)

    assert sales["top_selling_products"][0]["StockCode"] == "85048"
    assert sales["top_selling_products"][0]["Quantity"] == 2

@pytest.mark.parametrize(
    "first_customer,expected_customers,"
    "expected_missing,expected_data_coverage,"
    "expected_revenue_coverage,expected_top_customers",
    [
        pytest.param(
            "101", 1, 1, 50, 25,
            [{"Customer ID": "101", "Revenue": 10.0}],
            id="partially-known-customers",
        ),
        pytest.param(
            "", 0, 2, 0, 0, [],
            id="all-customers-unknown",
        ),
    ],
)
def test_upload_customer_coverage_scenarios(
    client,
    first_customer,
    expected_customers,
    expected_missing,
    expected_data_coverage,
    expected_revenue_coverage,
    expected_top_customers,
):
    content = (
        "Invoice,StockCode,Description,Quantity,"
        "InvoiceDate,Price,Customer ID,Country\n"
        f"001,85048,Kalem,1,2009-12-01,10,"
        f"{first_customer},United Kingdom\n"
        "002,22041,Defter,1,2009-12-02,30,"
        ",France\n"
    ).encode("utf-8")

    response = client.post(
        "/analysis/upload",
        files={
            "file": (
                "customer_coverage.csv",
                content,
                "text/csv",
            )
        },
    )

    assert response.status_code == 200

    result = response.json()

    cleaning = result["cleaning_metrics"]

    assert cleaning["raw_rows"] == 2
    assert cleaning["cleaned_rows"] == 2
    assert cleaning["removed_rows"] == 0
    assert cleaning["retention_rate"] == 100

    assert (
        cleaning["remaining_missing_customers"]
        == expected_missing
    )

    sales = result["sales_metrics"]

    assert sales["total_revenue"] == pytest.approx(40)
    assert sales["total_orders"] == 2
    assert sales["total_units_sold"] == 2
    assert sales["total_customers"] == expected_customers
    assert sales["average_order_value"] == pytest.approx(20)

    assert sales["customer_data_coverage"] == pytest.approx(
        expected_data_coverage
    )

    assert sales["customer_revenue_coverage"] == pytest.approx(
        expected_revenue_coverage
    )

    assert sales["top_revenue_customers"] == expected_top_customers

@pytest.mark.parametrize("extension", ["csv", "xlsx"])
def test_upload_preserves_identifier_zeros(
    client,
    extension,
):
    csv_content = (
        "Invoice,StockCode,Description,Quantity,"
        "InvoiceDate,Price,Customer ID,Country\n"
        "0001,00042,Kalem,1,2009-12-01,10,"
        "00007,United Kingdom\n"
        "1,42,Defter,1,2009-12-02,20,"
        "7,France\n"
    ).encode("utf-8")

    if extension == "xlsx":
        df = pd.read_csv(
            BytesIO(csv_content),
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

        content = buffer.getvalue()

    else:
        content = csv_content

    response = client.post(
        "/analysis/upload",
        files={
            "file": (
                f"identifiers.{extension}",
                content,
                "application/octet-stream",
            )
        },
    )

    assert response.status_code == 200

    sales = response.json()["sales_metrics"]

    assert sales["total_orders"] == 2
    assert sales["total_customers"] == 2
    assert sales["total_revenue"] == pytest.approx(30)

    product_codes = {
        item["StockCode"]
        for item in sales["top_selling_products"]
    }

    customer_ids = {
        item["Customer ID"]
        for item in sales["top_revenue_customers"]
    }

    assert product_codes == {"00042", "42"}
    assert customer_ids == {"00007", "7"}
def test_upload_missing_product_description(client):
    content = (
        "Invoice,StockCode,Description,Quantity,"
        "InvoiceDate,Price,Customer ID,Country\n"
        "001,85048,,2,2009-12-01,10,"
        "101,United Kingdom\n"
    ).encode("utf-8")

    response = client.post(
        "/analysis/upload",
        files={
            "file": (
                "missing_description.csv",
                content,
                "text/csv",
            )
        },
    )

    assert response.status_code == 200

    sales = response.json()["sales_metrics"]

    assert sales["total_revenue"] == pytest.approx(20)

    assert sales["top_selling_products"] == [
        {
            "StockCode": "85048",
            "Description": None,
            "Quantity": 2,
        }
    ]

    assert sales["top_revenue_products"] == [
        {
            "StockCode": "85048",
            "Description": None,
            "Revenue": 20.0,
        }
    ]
def test_upload_non_product_records(client):
    content = (
        "Invoice,StockCode,Description,Quantity,"
        "InvoiceDate,Price,Customer ID,Country\n"
        "001,85048,Kalem,2,2009-12-01,10,"
        "101,United Kingdom\n"
        "001,POST,Postage,1,2009-12-01,5,"
        "101,United Kingdom\n"
    ).encode("utf-8")

    response = client.post(
        "/analysis/upload",
        files={
            "file": (
                "non_product_records.csv",
                content,
                "text/csv",
            )
        },
    )

    assert response.status_code == 200

    sales = response.json()["sales_metrics"]

    assert sales["total_revenue"] == pytest.approx(25)
    assert sales["total_orders"] == 1

    assert sales["top_selling_products"] == [
        {
            "StockCode": "85048",
            "Description": "Kalem",
            "Quantity": 2,
        }
    ]

    assert sales["top_revenue_products"] == [
        {
            "StockCode": "85048",
            "Description": "Kalem",
            "Revenue": 20.0,
        }
    ]

@pytest.mark.parametrize(
    "headers",
    [
        pytest.param(
            "Order ID,SKU,Product Name,Qty,"
            "Order Date,Unit Price,Customer Code,Country Name",
            id="english-aliases",
        ),
        pytest.param(
            "Fatura No,Ürün Kodu,Ürün Adı,Adet,"
            "Fatura Tarihi,Birim Fiyat,Müşteri No,Ülke",
            id="turkish-aliases",
        ),
    ],
)
@pytest.mark.parametrize("extension", ["csv", "xlsx"])
def test_upload_alternative_column_names(
    client,
    headers,
    extension,
):
    csv_content = (
        f"{headers}\n"
        "0001,00042,Kalem,2,2009-12-01,10,"
        "00007,United Kingdom\n"
        "1,42,Defter,1,2009-12-02,5,"
        "7,France\n"
    ).encode("utf-8")

    if extension == "xlsx":
        columns = headers.split(",")

        df = pd.read_csv(
            BytesIO(csv_content),
            dtype={
                columns[0]: str,
                columns[1]: str,
                columns[6]: str,
            },
        )

        buffer = BytesIO()

        df.to_excel(
            buffer,
            index=False,
            engine="openpyxl",
        )

        content = buffer.getvalue()

    else:
        content = csv_content

    response = client.post(
        "/analysis/upload",
        files={
            "file": (
                f"alternative_schema.{extension}",
                content,
                "application/octet-stream",
            )
        },
    )

    assert response.status_code == 200

    result = response.json()

    assert result["metadata"]["sample_size"] == 2
    assert result["cleaning_metrics"]["cleaned_rows"] == 2

    sales = result["sales_metrics"]

    assert sales["total_revenue"] == pytest.approx(25)
    assert sales["total_orders"] == 2
    assert sales["total_customers"] == 2
    assert sales["total_units_sold"] == 3

    assert {
        item["StockCode"]
        for item in sales["top_selling_products"]
    } == {"00042", "42"}

    assert {
        item["Customer ID"]
        for item in sales["top_revenue_customers"]
    } == {"00007", "7"}

def test_upload_conflicting_column_aliases(client):
    content = (
        "Invoice,Order ID,StockCode,Description,"
        "Quantity,InvoiceDate,Price,Customer ID,Country\n"
        "001,002,85048,Kalem,1,2009-12-01,"
        "10,101,United Kingdom\n"
    ).encode("utf-8")

    response = client.post(
        "/analysis/upload",
        files={
            "file": (
                "conflicting_columns.csv",
                content,
                "text/csv",
            )
        },
    )

    assert response.status_code == 422

    assert (
        response.json()["detail"]
        == "Invalid or unreadable dataset."
    )

@pytest.fixture
def engine_upload_csv():
    return (
        "Invoice,StockCode,Description,Quantity,"
        "InvoiceDate,Price,Customer ID,Country\n"
        "001,85048,Kalem,2,2009-12-01,3.5,101,Turkey\n"
        "001,22041,Defter,1,2009-12-01,5.0,101,Turkey\n"
        "002,85048,Kalem,4,2009-12-02,3.5,102,France\n"
    ).encode("utf-8")

@pytest.mark.parametrize(
    "params,expected_engine",
    [
        ({}, "pandas"),
        ({"engine": "pandas"}, "pandas"),
        ({"engine": "duckdb"}, "duckdb"),
    ],
)
def test_upload_analytics_engine_selection(
    engine_upload_csv,
    monkeypatch,
    params,
    expected_engine,
):
    captured_engines = []

    original = analysis_module.analyze_file

    def tracked_analyze_file(
        file_path,
        *,
        engine="pandas",
    ):
        captured_engines.append(engine)

        return original(
            file_path,
            engine=engine,
        )

    monkeypatch.setattr(
        analysis_module,
        "analyze_file",
        tracked_analyze_file,
    )

    with TestClient(app) as client:
        response = client.post(
            "/analysis/upload",
            params=params,
            files={
                "file": (
                    "sales.csv",
                    engine_upload_csv,
                    "text/csv",
                )
            },
        )

    assert response.status_code == 200

    assert captured_engines == [expected_engine]

def test_upload_analytics_engine_parity(
    engine_upload_csv,
):
    with TestClient(app) as client:

        pandas_response = client.post(
            "/analysis/upload",
            params={"engine": "pandas"},
            files={
                "file": (
                    "sales.csv",
                    engine_upload_csv,
                    "text/csv",
                )
            },
        )

        duckdb_response = client.post(
            "/analysis/upload",
            params={"engine": "duckdb"},
            files={
                "file": (
                    "sales.csv",
                    engine_upload_csv,
                    "text/csv",
                )
            },
        )

    assert pandas_response.status_code == 200
    assert duckdb_response.status_code == 200

    pandas_report = pandas_response.json()
    duckdb_report = duckdb_response.json()

    for key in (
        "quality_metrics",
        "cleaning_metrics",
        "sales_metrics",
    ):
        assert pandas_report[key] == duckdb_report[key]

@pytest.mark.parametrize(
    "engine",
    ["invalid", "", "PANDAS"],
)
def test_upload_invalid_analytics_engine(
    engine_upload_csv,
    monkeypatch,
    engine,
):
    captured_calls = []

    def tracked_analyze_file(*args, **kwargs):

        captured_calls.append(True)

        raise AssertionError(
            "Analysis must not be executed."
        )

    monkeypatch.setattr(
        analysis_module,
        "analyze_file",
        tracked_analyze_file,
    )

    with TestClient(app) as client:

        response = client.post(
            "/analysis/upload",
            params={"engine": engine},
            files={
                "file": (
                    "sales.csv",
                    engine_upload_csv,
                    "text/csv",
                )
            },
        )

    assert response.status_code == 422

    body = response.json()

    assert set(body) == {"code", "detail"}

    assert isinstance(body["code"], str)
    assert isinstance(body["detail"], str)

    assert body["code"]
    assert body["detail"]

    assert captured_calls == []

def test_upload_analytics_engine_openapi():

    with TestClient(app) as client:
        response = client.get("/openapi.json")

    assert response.status_code == 200

    schema = response.json()

    operation = schema["paths"][
        "/analysis/upload"
    ]["post"]

    engine_parameter = next(
        parameter
        for parameter in operation["parameters"]
        if parameter["name"] == "engine"
    )

    assert engine_parameter["in"] == "query"

    assert engine_parameter["required"] is False

    parameter_schema = engine_parameter["schema"]

    assert parameter_schema["type"] == "string"

    assert set(parameter_schema["enum"]) == {
        "pandas",
        "duckdb",
    }

    assert parameter_schema["default"] == "pandas"
