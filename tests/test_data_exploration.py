import json
import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest

import backend.data_exploration as cli_module

from backend.analysis_service import analyze_file


@pytest.fixture
def cli_dataset(tmp_path, monkeypatch):
    df = pd.DataFrame({
        "Invoice": [
            "INV001",
            "INV002",
            "INV003",
            "CINV004",
            "INV005",
        ],
        "StockCode": [
            "A01", "B02", "C03", "A01", "D04"
        ],
        "Description": [
            "Kalem", "Defter", "Silgi",
            "Kalem", "Cetvel"
        ],
        "Quantity": [2, 3, 1, -2, 1],
        "Price": [10.0, 20.0, 20.0, 10.0, 0.0],
        "Customer ID": [
            "101", "102", "103", "101", "104"
        ],
        "InvoiceDate": pd.to_datetime([
            "2010-01-01",
            "2010-01-02",
            "2010-01-03",
            "2010-01-04",
            "2010-01-05",
        ]),
        "Country": ["United Kingdom"] * 5,
    })

    data_path = tmp_path / "retail.xlsx"

    df.to_excel(
        data_path,
        sheet_name="Year 2009-2010",
        index=False,
    )

    monkeypatch.setattr(
        cli_module,
        "DATA_PATH",
        data_path,
    )

    monkeypatch.setattr(
        cli_module,
        "BASE_DIR",
        tmp_path,
    )

    return data_path


@pytest.mark.parametrize(
    "sample_size, filename, expected_rows",
    [
        (1000, "data_quality_report.json", 5),
        (2, "data_quality_report_2.json", 2),
        (None, "data_quality_report_full.json", 5),
    ],
)
def test_cli_report_creation(
    cli_dataset,
    tmp_path,
    sample_size,
    filename,
    expected_rows,
):
    cli_module.main(sample_size=sample_size)

    report_path = tmp_path / "reports" / filename

    assert report_path.is_file()

    report = json.loads(
        report_path.read_text(encoding="utf-8")
    )

    assert report["cleaning_metrics"]["raw_rows"] == expected_rows
    assert report["metadata"]["sample_size"] == expected_rows


@pytest.mark.parametrize(
    "sample_size, filename",
    [
        (1000, "data_quality_report.json"),
        (2, "data_quality_report_2.json"),
        (None, "data_quality_report_full.json"),
    ],
)
def test_cli_analysis_service_parity(
    cli_dataset,
    tmp_path,
    sample_size,
    filename,
):
    cli_module.main(sample_size=sample_size)

    report_path = tmp_path / "reports" / filename

    actual = json.loads(
        report_path.read_text(encoding="utf-8")
    )

    expected = analyze_file(
        cli_dataset,
        sheet_name="Year 2009-2010",
        nrows=sample_size,
    )

    for section in (
        "quality_metrics",
        "cleaning_metrics",
        "sales_metrics",
    ):
        assert actual[section] == expected[section]


def test_cli_report_schema(
    cli_dataset,
    tmp_path,
):
    cli_module.main()

    report_path = (
        tmp_path / "reports" / "data_quality_report.json"
    )

    report = json.loads(
        report_path.read_text(encoding="utf-8")
    )

    assert set(report) == {
        "metadata",
        "quality_metrics",
        "cleaning_metrics",
        "sales_metrics",
    }

    assert len(report["sales_metrics"]) == 27

    json.dumps(report, allow_nan=False)


def test_cli_expected_sales_metrics(
    cli_dataset,
    tmp_path,
):
    cli_module.main()

    report_path = (
        tmp_path / "reports" / "data_quality_report.json"
    )

    report = json.loads(
        report_path.read_text(encoding="utf-8")
    )

    cleaning = report["cleaning_metrics"]
    sales = report["sales_metrics"]

    assert cleaning["raw_rows"] == 5
    assert cleaning["cleaned_rows"] == 3
    assert cleaning["removed_rows"] == 2
    assert cleaning["retention_rate"] == 60.0

    assert sales["total_revenue"] == 100.0
    assert sales["total_orders"] == 3
    assert sales["total_units_sold"] == 6
    assert sales["total_customers"] == 3
    assert sales["average_order_value"] == 33.33


def test_cli_preserves_source_file(
    cli_dataset,
):
    original_content = cli_dataset.read_bytes()

    cli_module.main()

    assert cli_dataset.read_bytes() == original_content


def test_cli_calls_analysis_service_once(
    cli_dataset,
    monkeypatch,
):
    original_function = (
        cli_module.analyze_dataframe_detailed
    )

    call_count = 0

    def tracked_analysis(*args, **kwargs):
        nonlocal call_count

        call_count += 1

        return original_function(
            *args,
            **kwargs,
        )

    monkeypatch.setattr(
        cli_module,
        "analyze_dataframe_detailed",
        tracked_analysis,
    )

    cli_module.main()

    assert call_count == 1


@pytest.mark.parametrize(
    "sample_size, expected_mode",
    [
        (1000, "Sample (1,000 rows)"),
        (2, "Sample (2 rows)"),
        (None, "Full Dataset"),
    ],
)
def test_cli_execution_mode_output(
    cli_dataset,
    capsys,
    sample_size,
    expected_mode,
):
    cli_module.main(sample_size=sample_size)

    captured = capsys.readouterr()

    assert expected_mode in captured.out
    assert captured.err == ""


def test_cli_analysis_sections(
    cli_dataset,
    capsys,
):
    cli_module.main()

    output = capsys.readouterr().out

    expected_sections = [
        "--- VERI DOGRULAMA ---",
        "--- IPTAL ISLEMI ANALIZI ---",
        "--- HAM VERI KALITESI OZETI ---",
        "--- ISLEM TURU SINIFLANDIRMASI ---",
        "--- OTOMATIK VERI KALITESI OZETI ---",
        "--- VERI TEMIZLEME PIPELINE ---",
        "--- VERI TEMIZLEME OZET RAPORU ---",
        "--- JSON RAPORU OLUSTURULUYOR ---",
        "--- SATIS ANALITIGI ---",
        "--- DAILY REVENUE ---",
        "--- MONTHLY REVENUE ---",
        "--- MONTHLY ORDERS ---",
        "--- DAILY ORDERS ---",
        "--- MONTHLY AOV ---",
        "--- MONTHLY UNITS SOLD ---",
        "--- MONTHLY REVENUE GROWTH ---",
        "--- CUSTOMER DATA COVERAGE ---",
        "--- TIME SERIES COVERAGE ---",
        "--- TOP 10 REVENUE PRODUCTS ---",
        "--- PERFORMANCE SUMMARY ---",
    ]

    for section in expected_sections:
        assert section in output


def test_cli_performance_output(
    cli_dataset,
    capsys,
):
    cli_module.main()

    output = capsys.readouterr().out

    performance_labels = [
        "Data loading:",
        "Validation:",
        "Classification:",
        "Data quality:",
        "Cleaning:",
        "Analytics:",
        "Analysis service:",
        "Total execution:",
    ]

    for label in performance_labels:
        assert label in output


def test_cli_missing_dataset(
    tmp_path,
    monkeypatch,
    capsys,
):
    monkeypatch.setattr(
        cli_module,
        "DATA_PATH",
        tmp_path / "missing.xlsx",
    )

    monkeypatch.setattr(
        cli_module,
        "BASE_DIR",
        tmp_path,
    )

    cli_module.main()

    output = capsys.readouterr().out

    assert "HATA: Veri dosyasi bulunamadi:" in output

    assert not (tmp_path / "reports").exists()


@pytest.mark.parametrize(
    "arguments",
    [
        ["--sample-size", "0"],
        ["--sample-size", "-1"],
        ["--sample-size", "abc"],
        ["--sample-size", "1.5"],
        ["--full", "--sample-size", "10"],
        ["--unknown"],
        ["--engine", "invalid"],
        ["--engine", ""],
        ["--engine", "PANDAS"],
    ],
)
def test_cli_invalid_arguments(arguments):
    project_root = (
        Path(__file__).resolve().parent.parent
    )

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "backend.data_exploration",
            *arguments,
        ],
        cwd=project_root,
        capture_output=True,
        text=True,
        timeout=60,
    )

    assert result.returncode == 2
    assert "error:" in result.stderr.lower()


def test_cli_help_argument():
    project_root = (
        Path(__file__).resolve().parent.parent
    )

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "backend.data_exploration",
            "--help",
        ],
        cwd=project_root,
        capture_output=True,
        text=True,
        timeout=60,
    )

    assert result.returncode == 0
    assert "--sample-size" in result.stdout
    assert "--full" in result.stdout
    assert "--engine" in result.stdout
    assert "{pandas,duckdb}" in result.stdout

@pytest.fixture
def cli_alias_dataset(cli_dataset):
    df = pd.read_excel(
        cli_dataset,
        sheet_name="Year 2009-2010",
        dtype=str,
    )

    df = df.rename(columns={
        "Invoice": "Order ID",
        "StockCode": "SKU",
        "Description": "Product Name",
        "Quantity": "Qty",
        "InvoiceDate": "Order Date",
        "Price": "Unit Price",
        "Customer ID": "Customer Code",
        "Country": "Country Name",
    })

    df.to_excel(
        cli_dataset,
        sheet_name="Year 2009-2010",
        index=False,
    )

    return cli_dataset


@pytest.mark.parametrize(
    "sample_size, filename, expected_rows",
    [
        (1000, "data_quality_report.json", 5),
        (2, "data_quality_report_2.json", 2),
        (None, "data_quality_report_full.json", 5),
    ],
)
def test_cli_alias_report_creation(
    cli_alias_dataset,
    tmp_path,
    sample_size,
    filename,
    expected_rows,
):
    cli_module.main(sample_size=sample_size)

    report_path = tmp_path / "reports" / filename

    assert report_path.is_file()

    report = json.loads(
        report_path.read_text(encoding="utf-8")
    )

    assert report["metadata"]["sample_size"] == expected_rows
    assert report["cleaning_metrics"]["raw_rows"] == expected_rows
    assert len(report["sales_metrics"]) == 27


@pytest.mark.parametrize(
    "sample_size, filename",
    [
        (1000, "data_quality_report.json"),
        (2, "data_quality_report_2.json"),
        (None, "data_quality_report_full.json"),
    ],
)
def test_cli_alias_service_parity(
    cli_alias_dataset,
    tmp_path,
    sample_size,
    filename,
):
    cli_module.main(sample_size=sample_size)

    actual = json.loads(
        (tmp_path / "reports" / filename)
        .read_text(encoding="utf-8")
    )

    expected = analyze_file(
        cli_alias_dataset,
        sheet_name="Year 2009-2010",
        nrows=sample_size,
    )

    for section in (
        "quality_metrics",
        "cleaning_metrics",
        "sales_metrics",
    ):
        assert actual[section] == expected[section]


def test_cli_alias_expected_metrics(
    cli_alias_dataset,
    tmp_path,
):
    cli_module.main()

    report = json.loads(
        (
            tmp_path
            / "reports"
            / "data_quality_report.json"
        ).read_text(encoding="utf-8")
    )

    cleaning = report["cleaning_metrics"]
    sales = report["sales_metrics"]

    assert cleaning["raw_rows"] == 5
    assert cleaning["cleaned_rows"] == 3
    assert cleaning["removed_rows"] == 2
    assert cleaning["retention_rate"] == 60.0

    assert sales["total_revenue"] == 100.0
    assert sales["total_orders"] == 3
    assert sales["total_units_sold"] == 6
    assert sales["total_customers"] == 3
    assert sales["average_order_value"] == 33.33


def test_cli_alias_strict_json(
    cli_alias_dataset,
    tmp_path,
):
    cli_module.main()

    report = json.loads(
        (
            tmp_path
            / "reports"
            / "data_quality_report.json"
        ).read_text(encoding="utf-8")
    )

    assert set(report) == {
        "metadata",
        "quality_metrics",
        "cleaning_metrics",
        "sales_metrics",
    }

    json.dumps(report, allow_nan=False)


def test_cli_alias_preserves_source(
    cli_alias_dataset,
):
    original = cli_alias_dataset.read_bytes()

    cli_module.main()

    assert cli_alias_dataset.read_bytes() == original


def test_cli_alias_output(
    cli_alias_dataset,
    capsys,
):
    cli_module.main()

    captured = capsys.readouterr()

    assert "Veri dogrulama basarili!" in captured.out
    assert "Toplam satis geliri: 100.00" in captured.out
    assert "Toplam benzersiz siparis sayisi: 3" in captured.out
    assert "--- PERFORMANCE SUMMARY ---" in captured.out
    assert captured.err == ""


def test_cli_alias_preserves_leading_zeros(
    cli_alias_dataset,
    monkeypatch,
):
    df = pd.read_excel(
        cli_alias_dataset,
        dtype=str,
    )

    df["Order ID"] = [
        "0001", "0002", "0003", "C0004", "0005"
    ]

    df["SKU"] = [
        "001", "002", "003", "001", "004"
    ]

    df["Customer Code"] = [
        "0101", "0102", "0103", "0101", "0104"
    ]

    df.to_excel(
        cli_alias_dataset,
        sheet_name="Year 2009-2010",
        index=False,
    )

    original_analysis = (
        cli_module.analyze_dataframe_detailed
    )

    def tracked_analysis(*args, **kwargs):
        result = original_analysis(*args, **kwargs)

        validated = result.validated_df

        assert validated["Invoice"].iloc[0] == "0001"
        assert validated["StockCode"].iloc[0] == "001"
        assert validated["Customer ID"].iloc[0] == "0101"

        return result

    monkeypatch.setattr(
        cli_module,
        "analyze_dataframe_detailed",
        tracked_analysis,
    )

    cli_module.main()


def test_cli_alias_conflicting_columns(
    cli_alias_dataset,
    tmp_path,
):
    df = pd.read_excel(
        cli_alias_dataset,
        dtype=str,
    )

    df["Invoice"] = df["Order ID"]

    df.to_excel(
        cli_alias_dataset,
        sheet_name="Year 2009-2010",
        index=False,
    )

    with pytest.raises(
        ValueError,
        match="Duplicate column names",
    ):
        cli_module.main()

    assert not (tmp_path / "reports").exists()

@pytest.mark.parametrize(
    "arguments",
    [
        ["--sample-size", "0"],
        ["--sample-size", "-1"],
    ],
)
def test_cli_entrypoint_invalid_sample_size(
    monkeypatch,
    capsys,
    arguments,
):
    import runpy

    monkeypatch.setattr(
        sys,
        "argv",
        ["data_exploration.py", *arguments],
    )

    with pytest.raises(SystemExit) as exc_info:
        runpy.run_path(
            cli_module.__file__,
            run_name="__main__",
        )

    assert exc_info.value.code == 2

    assert (
        "--sample-size must be greater than zero"
        in capsys.readouterr().err
    )

@pytest.mark.parametrize(
    "arguments, expected_mode, expected_engine",
    [
        (
            [],
            "Sample (1,000 rows)",
            "pandas",
        ),
        (
            ["--sample-size", "2"],
            "Sample (2 rows)",
            "pandas",
        ),
        (
            ["--full"],
            "Full Dataset",
            "pandas",
        ),
        (
            ["--engine", "pandas"],
            "Sample (1,000 rows)",
            "pandas",
        ),
        (
            ["--sample-size", "2", "--engine", "duckdb"],
            "Sample (2 rows)",
            "duckdb",
        ),
        (
            ["--full", "--engine", "duckdb"],
            "Full Dataset",
            "duckdb",
        ),
    ],
)
def test_cli_entrypoint_execution_modes(
    monkeypatch,
    capsys,
    arguments,
    expected_mode,
    expected_engine,
):
    import runpy

    monkeypatch.setattr(
        sys,
        "argv",
        ["data_exploration.py", *arguments],
    )

    monkeypatch.setattr(
        Path,
        "exists",
        lambda self: False,
    )

    runpy.run_path(
        cli_module.__file__,
        run_name="__main__",
    )

    output = capsys.readouterr().out

    assert expected_mode in output

    assert f"Analiz motoru: {expected_engine}" in output

    assert "HATA: Veri dosyasi bulunamadi:" in output


@pytest.mark.parametrize(
    "engine_kwargs,expected_engine",
    [
        ({}, "pandas"),
        ({"engine": "pandas"}, "pandas"),
        ({"engine": "duckdb"}, "duckdb"),
    ],
)
def test_cli_analytics_engine_selection(
    cli_dataset,
    tmp_path,
    monkeypatch,
    capsys,
    engine_kwargs,
    expected_engine,
):
    captured_engines = []

    original = cli_module.analyze_dataframe_detailed

    def tracked_analysis(
        df,
        *,
        source="dataframe",
        engine="pandas",
    ):
        captured_engines.append(engine)

        return original(
            df,
            source=source,
            engine=engine,
        )

    monkeypatch.setattr(
        cli_module,
        "analyze_dataframe_detailed",
        tracked_analysis,
    )

    cli_module.main(
        sample_size=1000,
        **engine_kwargs,
    )

    assert captured_engines == [expected_engine]

    output = capsys.readouterr().out

    assert f"Analiz motoru: {expected_engine}" in output

    report_path = (
        tmp_path
        / "reports"
        / "data_quality_report.json"
    )

    assert report_path.is_file()

    actual = json.loads(
        report_path.read_text(encoding="utf-8")
    )

    expected = analyze_file(
        cli_dataset,
        sheet_name="Year 2009-2010",
        nrows=1000,
        engine="pandas",
    )

    for section in (
        "quality_metrics",
        "cleaning_metrics",
        "sales_metrics",
    ):
        assert actual[section] == expected[section]
