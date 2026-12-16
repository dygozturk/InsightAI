import json

import pandas as pd
import pytest

import backend.analysis_service as service_module
import backend.data_pipeline as pipeline_module

from backend.data_quality import (
    classify_transactions,
)

from backend.data_validation import (
    validate_retail_dataset,
)

from backend.data_pipeline import (
    clean_classified_transactions,
    run_cleaning_pipeline,
    generate_cleaning_summary,
)

from backend.analytics import (
    generate_sales_summary,
)

from backend.analysis_service import (
    AnalysisResult,
    analyze_dataframe,
    analyze_dataframe_detailed,
    analyze_file,
)



@pytest.fixture
def sample_retail_data():
    """Servis testleri icin kontrollu e-ticaret verisi."""

    return pd.DataFrame({
        "Invoice": [
            "INV001",
            "INV001",
            "INV002",
            "CINV003",
            "INV004",
            "INV005",
        ],
        "StockCode": [
            "A01",
            "A01",
            "B02",
            "A01",
            "C03",
            "D04",
        ],
        "Description": [
            "Kalem",
            "Kalem",
            "Defter",
            "Kalem",
            "Silgi",
            "Cetvel",
        ],
        "Quantity": [2, 2, 3, -1, 4, 1],
        "InvoiceDate": pd.to_datetime([
            "2010-01-01",
            "2010-01-01",
            "2010-01-15",
            "2010-01-20",
            "2010-02-28",
            "2010-02-28",
        ]),
        "Price": [10.0, 10.0, 20.0, 10.0, 5.0, 0.0],
        "Customer ID": [
            "101",
            "101",
            "102",
            "101",
            None,
            "103",
        ],
        "Country": ["United Kingdom"] * 6,
    })


def test_analyze_dataframe_returns_expected_sections(
    sample_retail_data,
):
    result = analyze_dataframe(sample_retail_data)

    assert set(result.keys()) == {
        "metadata",
        "quality_metrics",
        "cleaning_metrics",
        "sales_metrics",
    }


def test_analyze_dataframe_metadata(
    sample_retail_data,
):
    result = analyze_dataframe(
        sample_retail_data,
        source="test_dataset.csv",
    )

    metadata = result["metadata"]

    assert metadata["source"] == "test_dataset.csv"
    assert metadata["report_type"] == "data_quality"
    assert metadata["sample_size"] == 6
    assert isinstance(metadata["generated_at"], str)


def test_analyze_dataframe_default_source(
    sample_retail_data,
):
    result = analyze_dataframe(sample_retail_data)

    assert result["metadata"]["source"] == "dataframe"


def test_analyze_dataframe_quality_metrics(
    sample_retail_data,
):
    result = analyze_dataframe(sample_retail_data)

    quality = result["quality_metrics"]

    assert quality["total_rows"] == 6
    assert quality["total_columns"] == 10
    assert quality["missing_values"] == 1
    assert quality["duplicate_rows"] == 1
    assert quality["invalid_quantity"] == 1
    assert quality["invalid_price"] == 1


def test_analyze_dataframe_cleaning_metrics(
    sample_retail_data,
):
    result = analyze_dataframe(sample_retail_data)

    cleaning = result["cleaning_metrics"]

    assert cleaning["raw_rows"] == 6
    assert cleaning["cleaned_rows"] == 3
    assert cleaning["removed_rows"] == 3
    assert cleaning["retention_rate"] == 50.0
    assert cleaning["remaining_duplicates"] == 0
    assert cleaning["remaining_missing_customers"] == 1


def test_analyze_dataframe_sales_metrics(
    sample_retail_data,
):
    result = analyze_dataframe(sample_retail_data)

    sales = result["sales_metrics"]

    assert sales["total_revenue"] == 100.0
    assert sales["total_orders"] == 3
    assert sales["total_units_sold"] == 9
    assert sales["average_order_value"] == 33.33
    assert sales["average_items_per_order"] == 3.0


def test_analyze_dataframe_customer_metrics(
    sample_retail_data,
):
    result = analyze_dataframe(sample_retail_data)

    sales = result["sales_metrics"]

    assert sales["total_customers"] == 2
    assert sales["customer_data_coverage"] == 66.67
    assert sales["customer_revenue_coverage"] == 80.0
    assert sales["average_revenue_per_customer"] == 40.0


def test_analyze_dataframe_preserves_sales_schema(
    sample_retail_data,
):
    result = analyze_dataframe(sample_retail_data)

    assert len(result["sales_metrics"]) == 27


def test_analyze_dataframe_does_not_modify_input(
    sample_retail_data,
):
    original_df = sample_retail_data.copy(deep=True)

    analyze_dataframe(sample_retail_data)

    pd.testing.assert_frame_equal(
        sample_retail_data,
        original_df,
    )


def test_analyze_dataframe_is_json_serializable(
    sample_retail_data,
):
    result = analyze_dataframe(sample_retail_data)

    serialized = json.dumps(
        result,
        allow_nan=False,
    )

    restored = json.loads(serialized)

    assert restored == result


def test_analyze_dataframe_rejects_empty_dataframe():
    with pytest.raises(
        ValueError,
        match="Dataset contains no rows",
    ):
        analyze_dataframe(pd.DataFrame())


def test_analyze_dataframe_rejects_invalid_input():
    with pytest.raises(
        TypeError,
        match="Input must be a pandas DataFrame",
    ):
        analyze_dataframe(None)


def test_analyze_dataframe_rejects_missing_columns(
    sample_retail_data,
):
    invalid_df = sample_retail_data.drop(
        columns=["Price"]
    )

    with pytest.raises(
        ValueError,
        match="Missing required columns: Price",
    ):
        analyze_dataframe(invalid_df)


def test_analyze_dataframe_produces_no_console_output(
    sample_retail_data,
    capsys,
):
    analyze_dataframe(sample_retail_data)

    captured = capsys.readouterr()

    assert captured.out == ""
    assert captured.err == ""

def test_analyze_file_csv(
    sample_retail_data,
    tmp_path,
):
    file_path = tmp_path / "retail.csv"

    sample_retail_data.to_csv(
        file_path,
        index=False,
    )

    result = analyze_file(file_path)

    assert result["metadata"]["source"] == "retail.csv"
    assert result["metadata"]["sample_size"] == 6
    assert result["sales_metrics"]["total_revenue"] == 100.0
    assert result["cleaning_metrics"]["cleaned_rows"] == 3


def test_analyze_file_excel(
    sample_retail_data,
    tmp_path,
):
    file_path = tmp_path / "retail.xlsx"

    sample_retail_data.to_excel(
        file_path,
        index=False,
    )

    result = analyze_file(file_path)

    assert result["metadata"]["source"] == "retail.xlsx"
    assert result["metadata"]["sample_size"] == 6
    assert result["sales_metrics"]["total_revenue"] == 100.0
    assert result["cleaning_metrics"]["cleaned_rows"] == 3


def test_analyze_file_string_path(
    sample_retail_data,
    tmp_path,
):
    file_path = tmp_path / "retail.csv"

    sample_retail_data.to_csv(
        file_path,
        index=False,
    )

    result = analyze_file(str(file_path))

    assert result["sales_metrics"]["total_revenue"] == 100.0


@pytest.mark.parametrize(
    "extension",
    [".csv", ".xlsx"],
)
def test_analyze_file_row_limit(
    sample_retail_data,
    tmp_path,
    extension,
):
    file_path = tmp_path / f"retail{extension}"

    if extension == ".csv":
        sample_retail_data.to_csv(
            file_path,
            index=False,
        )
    else:
        sample_retail_data.to_excel(
            file_path,
            index=False,
        )

    result = analyze_file(
        file_path,
        nrows=3,
    )

    assert result["metadata"]["sample_size"] == 3
    assert result["cleaning_metrics"]["cleaned_rows"] == 2
    assert result["sales_metrics"]["total_revenue"] == 80.0


@pytest.mark.parametrize(
    "sheet_name",
    ["Selected", 1],
)
def test_analyze_file_excel_sheet_selection(
    sample_retail_data,
    tmp_path,
    sheet_name,
):
    file_path = tmp_path / "retail.xlsx"

    with pd.ExcelWriter(
        file_path,
        engine="openpyxl",
    ) as writer:
        sample_retail_data.iloc[:1].to_excel(
            writer,
            sheet_name="First",
            index=False,
        )

        sample_retail_data.to_excel(
            writer,
            sheet_name="Selected",
            index=False,
        )

    result = analyze_file(
        file_path,
        sheet_name=sheet_name,
    )

    assert result["metadata"]["sample_size"] == 6
    assert result["sales_metrics"]["total_revenue"] == 100.0


def test_analyze_file_custom_delimiter(
    sample_retail_data,
    tmp_path,
):
    file_path = tmp_path / "retail.csv"

    sample_retail_data.to_csv(
        file_path,
        index=False,
        sep=";",
    )

    result = analyze_file(
        file_path,
        delimiter=";",
    )

    assert result["sales_metrics"]["total_revenue"] == 100.0


def test_analyze_file_custom_encoding(
    sample_retail_data,
    tmp_path,
):
    file_path = tmp_path / "retail.csv"

    df = sample_retail_data.copy()

    df.loc[0, "Description"] = "Özel Ürün"
    df.loc[1, "Description"] = "Özel Ürün"

    df.to_csv(
        file_path,
        index=False,
        encoding="cp1254",
    )

    result = analyze_file(
        file_path,
        encoding="cp1254",
    )

    descriptions = [
        product["Description"]
        for product in result["sales_metrics"][
            "top_selling_products"
        ]
    ]

    assert "Özel Ürün" in descriptions


@pytest.mark.parametrize(
    "extension",
    [".csv", ".xlsx"],
)
def test_analyze_file_dataframe_parity(
    sample_retail_data,
    tmp_path,
    extension,
):
    file_path = tmp_path / f"retail{extension}"

    if extension == ".csv":
        sample_retail_data.to_csv(
            file_path,
            index=False,
        )
    else:
        sample_retail_data.to_excel(
            file_path,
            index=False,
        )

    file_result = analyze_file(file_path)

    dataframe_result = analyze_dataframe(
        sample_retail_data,
        source=file_path.name,
    )

    for section in (
        "quality_metrics",
        "cleaning_metrics",
        "sales_metrics",
    ):
        assert (
            file_result[section]
            == dataframe_result[section]
        )


def test_analyze_file_json_serializable(
    sample_retail_data,
    tmp_path,
):
    file_path = tmp_path / "retail.csv"

    sample_retail_data.to_csv(
        file_path,
        index=False,
    )

    result = analyze_file(file_path)

    serialized = json.dumps(
        result,
        allow_nan=False,
    )

    assert json.loads(serialized) == result


def test_analyze_file_creates_no_report_file(
    sample_retail_data,
    tmp_path,
    monkeypatch,
):
    monkeypatch.chdir(tmp_path)

    file_path = tmp_path / "retail.csv"

    sample_retail_data.to_csv(
        file_path,
        index=False,
    )

    before = set(tmp_path.rglob("*"))

    analyze_file(file_path)

    after = set(tmp_path.rglob("*"))

    assert before == after


def test_analyze_file_preserves_source_file(
    sample_retail_data,
    tmp_path,
):
    file_path = tmp_path / "retail.csv"

    sample_retail_data.to_csv(
        file_path,
        index=False,
    )

    original_content = file_path.read_bytes()

    analyze_file(file_path)

    assert file_path.read_bytes() == original_content


def test_analyze_file_produces_no_console_output(
    sample_retail_data,
    tmp_path,
    capsys,
):
    file_path = tmp_path / "retail.csv"

    sample_retail_data.to_csv(
        file_path,
        index=False,
    )

    analyze_file(file_path)

    captured = capsys.readouterr()

    assert captured.out == ""
    assert captured.err == ""

def test_analyze_file_rejects_missing_file(tmp_path):
    file_path = tmp_path / "missing.csv"

    with pytest.raises(
        FileNotFoundError,
        match="File not found",
    ):
        analyze_file(file_path)


def test_analyze_file_rejects_directory(tmp_path):
    with pytest.raises(
        ValueError,
        match="The provided path is not a file",
    ):
        analyze_file(tmp_path)


def test_analyze_file_rejects_unsupported_format(
    tmp_path,
):
    file_path = tmp_path / "retail.txt"

    file_path.write_text(
        "Invalid file format",
        encoding="utf-8",
    )

    with pytest.raises(
        ValueError,
        match="Unsupported file format",
    ):
        analyze_file(file_path)


@pytest.mark.parametrize(
    "extension",
    [".csv", ".xlsx"],
)
def test_analyze_file_rejects_empty_file(
    tmp_path,
    extension,
):
    file_path = tmp_path / f"empty{extension}"

    file_path.touch()

    with pytest.raises(
        ValueError,
        match="File is empty",
    ):
        analyze_file(file_path)


def test_analyze_file_rejects_corrupted_excel(
    tmp_path,
):
    file_path = tmp_path / "corrupted.xlsx"

    file_path.write_bytes(
        b"This is not a valid Excel archive"
    )

    with pytest.raises(
        ValueError,
        match="Invalid or corrupted Excel file",
    ):
        analyze_file(file_path)


def test_analyze_file_rejects_missing_excel_sheet(
    sample_retail_data,
    tmp_path,
):
    file_path = tmp_path / "retail.xlsx"

    sample_retail_data.to_excel(
        file_path,
        index=False,
        sheet_name="Retail",
    )

    with pytest.raises(
        ValueError,
        match="Unable to read dataset",
    ):
        analyze_file(
            file_path,
            sheet_name="MissingSheet",
        )


@pytest.mark.parametrize(
    "invalid_nrows",
    [0, -1, 1.5, "10", True],
)
def test_analyze_file_rejects_invalid_row_limit(
    sample_retail_data,
    tmp_path,
    invalid_nrows,
):
    file_path = tmp_path / "retail.csv"

    sample_retail_data.to_csv(
        file_path,
        index=False,
    )

    with pytest.raises(
        ValueError,
        match="nrows must be a positive integer or None",
    ):
        analyze_file(
            file_path,
            nrows=invalid_nrows,
        )


@pytest.mark.parametrize(
    "extension",
    [".csv", ".xlsx"],
)
def test_analyze_file_rejects_header_only_dataset(
    sample_retail_data,
    tmp_path,
    extension,
):
    file_path = tmp_path / f"empty{extension}"

    empty_df = sample_retail_data.iloc[:0]

    if extension == ".csv":
        empty_df.to_csv(
            file_path,
            index=False,
        )
    else:
        empty_df.to_excel(
            file_path,
            index=False,
        )

    with pytest.raises(
        ValueError,
        match="Dataset contains no rows",
    ):
        analyze_file(file_path)


@pytest.mark.parametrize(
    "extension",
    [".csv", ".xlsx"],
)
def test_analyze_file_rejects_missing_required_column(
    sample_retail_data,
    tmp_path,
    extension,
):
    file_path = tmp_path / f"invalid{extension}"

    invalid_df = sample_retail_data.drop(
        columns=["Price"]
    )

    if extension == ".csv":
        invalid_df.to_csv(
            file_path,
            index=False,
        )
    else:
        invalid_df.to_excel(
            file_path,
            index=False,
        )

    with pytest.raises(
        ValueError,
        match="Missing required columns: Price",
    ):
        analyze_file(file_path)

def test_analyze_dataframe_all_cancelled(
    sample_retail_data,
):
    df = sample_retail_data.copy()

    df["Invoice"] = [
        f"CINV{i}" for i in range(len(df))
    ]

    df["Quantity"] = -1
    df["Price"] = 10.0

    result = analyze_dataframe(df)

    cleaning = result["cleaning_metrics"]
    sales = result["sales_metrics"]

    assert cleaning["raw_rows"] == 6
    assert cleaning["cleaned_rows"] == 0
    assert cleaning["removed_rows"] == 6
    assert cleaning["retention_rate"] == 0.0

    assert sales["total_revenue"] == 0.0
    assert sales["total_orders"] == 0
    assert sales["total_units_sold"] == 0
    assert sales["average_order_value"] == 0.0
    assert sales["total_customers"] == 0

    json.dumps(result, allow_nan=False)


def test_analyze_dataframe_all_review(
    sample_retail_data,
):
    df = sample_retail_data.copy()

    df["Invoice"] = [
        f"INV{i}" for i in range(len(df))
    ]

    df["Quantity"] = 1
    df["Price"] = 0.0

    result = analyze_dataframe(df)

    assert result["cleaning_metrics"]["cleaned_rows"] == 0
    assert result["sales_metrics"]["total_revenue"] == 0.0
    assert result["sales_metrics"]["total_orders"] == 0

    json.dumps(result, allow_nan=False)


def test_analyze_dataframe_all_customers_missing(
    sample_retail_data,
):
    df = sample_retail_data.copy()

    df["Customer ID"] = None

    result = analyze_dataframe(df)

    cleaning = result["cleaning_metrics"]
    sales = result["sales_metrics"]

    assert cleaning["cleaned_rows"] == 3
    assert cleaning["remaining_missing_customers"] == 3

    assert sales["total_revenue"] == 100.0
    assert sales["total_customers"] == 0
    assert sales["customer_data_coverage"] == 0.0
    assert sales["customer_revenue_coverage"] == 0.0
    assert sales["average_revenue_per_customer"] == 0.0
    assert sales["top_revenue_customers"] == []


def test_analyze_dataframe_single_valid_record(
    sample_retail_data,
):
    df = sample_retail_data.iloc[:1].copy()

    result = analyze_dataframe(df)

    cleaning = result["cleaning_metrics"]
    sales = result["sales_metrics"]

    assert cleaning["raw_rows"] == 1
    assert cleaning["cleaned_rows"] == 1
    assert cleaning["retention_rate"] == 100.0

    assert sales["total_revenue"] == 20.0
    assert sales["total_orders"] == 1
    assert sales["total_units_sold"] == 2
    assert sales["total_customers"] == 1
    assert sales["average_order_value"] == 20.0


def test_analyze_dataframe_repeated_execution(
    sample_retail_data,
):
    first_result = analyze_dataframe(
        sample_retail_data
    )

    second_result = analyze_dataframe(
        sample_retail_data
    )

    for section in (
        "quality_metrics",
        "cleaning_metrics",
        "sales_metrics",
    ):
        assert (
            first_result[section]
            == second_result[section]
        )


def test_analyze_dataframe_results_are_independent(
    sample_retail_data,
):
    first_result = analyze_dataframe(
        sample_retail_data
    )

    second_result = analyze_dataframe(
        sample_retail_data
    )

    first_result["sales_metrics"]["total_revenue"] = -999

    first_result["cleaning_metrics"]["cleaned_rows"] = -1

    first_result["sales_metrics"][
        "top_selling_products"
    ].clear()

    assert (
        second_result["sales_metrics"]["total_revenue"]
        == 100.0
    )

    assert (
        second_result["cleaning_metrics"]["cleaned_rows"]
        == 3
    )

    assert len(
        second_result["sales_metrics"][
            "top_selling_products"
        ]
    ) == 3

def test_clean_classified_transactions_pipeline_parity(
    sample_retail_data,
):
    validated_df = validate_retail_dataset(
        sample_retail_data
    )

    classified_df = classify_transactions(
        validated_df
    )

    expected = run_cleaning_pipeline(
        validated_df
    )

    actual = clean_classified_transactions(
        classified_df
    )

    pd.testing.assert_frame_equal(
        actual,
        expected,
    )


def test_clean_classified_transactions_no_mutation(
    sample_retail_data,
):
    classified_df = classify_transactions(
        sample_retail_data
    )

    original_df = classified_df.copy(deep=True)

    clean_classified_transactions(
        classified_df
    )

    pd.testing.assert_frame_equal(
        classified_df,
        original_df,
    )


@pytest.mark.parametrize(
    "missing_column",
    ["IsCancelled", "TransactionType"],
)
def test_clean_classified_transactions_missing_column(
    sample_retail_data,
    missing_column,
):
    classified_df = classify_transactions(
        sample_retail_data
    )

    invalid_df = classified_df.drop(
        columns=[missing_column]
    )

    with pytest.raises(
        ValueError,
        match=f"Missing required column: {missing_column}",
    ):
        clean_classified_transactions(
            invalid_df
        )


def test_clean_classified_transactions_no_reclassification(
    sample_retail_data,
    monkeypatch,
):
    classified_df = classify_transactions(
        sample_retail_data
    )

    def forbidden_classification(*args, **kwargs):
        pytest.fail(
            "Redundant classification detected"
        )

    monkeypatch.setattr(
        pipeline_module,
        "classify_transactions",
        forbidden_classification,
    )

    result = clean_classified_transactions(
        classified_df
    )

    assert len(result) == 3


def test_run_cleaning_pipeline_classifies_once(
    sample_retail_data,
    monkeypatch,
):
    original_function = (
        pipeline_module.classify_transactions
    )

    call_count = 0

    def tracked_classification(*args, **kwargs):
        nonlocal call_count

        call_count += 1

        return original_function(
            *args,
            **kwargs,
        )

    monkeypatch.setattr(
        pipeline_module,
        "classify_transactions",
        tracked_classification,
    )

    run_cleaning_pipeline(
        sample_retail_data
    )

    assert call_count == 1


def test_analyze_dataframe_classifies_once(
    sample_retail_data,
    monkeypatch,
):
    original_function = (
        service_module.classify_transactions
    )

    call_count = 0

    def tracked_classification(*args, **kwargs):
        nonlocal call_count

        call_count += 1

        return original_function(
            *args,
            **kwargs,
        )

    monkeypatch.setattr(
        service_module,
        "classify_transactions",
        tracked_classification,
    )

    monkeypatch.setattr(
        pipeline_module,
        "classify_transactions",
        tracked_classification,
    )

    result = analyze_dataframe(
        sample_retail_data
    )

    assert call_count == 1
    assert result["sales_metrics"]["total_revenue"] == 100.0


def test_analyze_dataframe_optimized_pipeline_parity(
    sample_retail_data,
):
    validated_df = validate_retail_dataset(
        sample_retail_data
    )

    legacy_cleaned_df = run_cleaning_pipeline(
        validated_df
    )

    expected_cleaning = generate_cleaning_summary(
        validated_df,
        legacy_cleaned_df,
    )

    expected_sales = generate_sales_summary(
        legacy_cleaned_df
    )

    result = analyze_dataframe(
        sample_retail_data
    )

    assert (
        result["cleaning_metrics"]
        == expected_cleaning
    )

    assert (
        result["sales_metrics"]
        == expected_sales
    )


@pytest.mark.parametrize(
    "scenario",
    ["all_cancelled", "all_review", "all_sales"],
)
def test_clean_classified_transactions_edge_case_parity(
    sample_retail_data,
    scenario,
):
    df = sample_retail_data.copy()

    if scenario == "all_cancelled":
        df["Invoice"] = [
            f"CINV{i}" for i in range(len(df))
        ]

        df["Quantity"] = -1
        df["Price"] = 10.0

    elif scenario == "all_review":
        df["Invoice"] = [
            f"INV{i}" for i in range(len(df))
        ]

        df["Quantity"] = 1
        df["Price"] = 0.0

    else:
        df["Invoice"] = [
            f"INV{i}" for i in range(len(df))
        ]

        df["Quantity"] = 1
        df["Price"] = 10.0

    validated_df = validate_retail_dataset(df)

    classified_df = classify_transactions(
        validated_df
    )

    expected = run_cleaning_pipeline(
        validated_df
    )

    actual = clean_classified_transactions(
        classified_df
    )

    pd.testing.assert_frame_equal(
        actual,
        expected,
    )


def test_detailed_analysis_result_type(
    sample_retail_data,
):
    result = analyze_dataframe_detailed(
        sample_retail_data
    )

    assert isinstance(result, AnalysisResult)


def test_detailed_analysis_dataframe_types(
    sample_retail_data,
):
    result = analyze_dataframe_detailed(
        sample_retail_data
    )

    assert isinstance(result.validated_df, pd.DataFrame)
    assert isinstance(result.classified_df, pd.DataFrame)
    assert isinstance(result.cleaned_df, pd.DataFrame)


def test_detailed_analysis_row_counts(
    sample_retail_data,
):
    result = analyze_dataframe_detailed(
        sample_retail_data
    )

    assert len(result.validated_df) == 6
    assert len(result.classified_df) == 6
    assert len(result.cleaned_df) == 3


def test_detailed_analysis_validation_parity(
    sample_retail_data,
):
    expected = validate_retail_dataset(
        sample_retail_data
    )

    result = analyze_dataframe_detailed(
        sample_retail_data
    )

    pd.testing.assert_frame_equal(
        result.validated_df,
        expected,
    )


def test_detailed_analysis_classification_parity(
    sample_retail_data,
):
    validated_df = validate_retail_dataset(
        sample_retail_data
    )

    expected = classify_transactions(
        validated_df
    )

    result = analyze_dataframe_detailed(
        sample_retail_data
    )

    pd.testing.assert_frame_equal(
        result.classified_df,
        expected,
    )


def test_detailed_analysis_cleaning_parity(
    sample_retail_data,
):
    validated_df = validate_retail_dataset(
        sample_retail_data
    )

    expected = run_cleaning_pipeline(
        validated_df
    )

    result = analyze_dataframe_detailed(
        sample_retail_data
    )

    pd.testing.assert_frame_equal(
        result.cleaned_df,
        expected,
    )


def test_detailed_analysis_report_schema(
    sample_retail_data,
):
    result = analyze_dataframe_detailed(
        sample_retail_data
    )

    assert set(result.report) == {
        "metadata",
        "quality_metrics",
        "cleaning_metrics",
        "sales_metrics",
    }

    assert len(result.report["sales_metrics"]) == 27


def test_detailed_analysis_report_parity(
    sample_retail_data,
):
    detailed_result = analyze_dataframe_detailed(
        sample_retail_data,
        source="retail.csv",
    )

    standard_result = analyze_dataframe(
        sample_retail_data,
        source="retail.csv",
    )

    for section in (
        "quality_metrics",
        "cleaning_metrics",
        "sales_metrics",
    ):
        assert (
            detailed_result.report[section]
            == standard_result[section]
        )


def test_detailed_analysis_metadata(
    sample_retail_data,
):
    result = analyze_dataframe_detailed(
        sample_retail_data,
        source="retail.xlsx",
    )

    metadata = result.report["metadata"]

    assert metadata["source"] == "retail.xlsx"
    assert metadata["sample_size"] == 6
    assert metadata["report_type"] == "data_quality"


def test_detailed_analysis_json_serializable(
    sample_retail_data,
):
    result = analyze_dataframe_detailed(
        sample_retail_data
    )

    serialized = json.dumps(
        result.report,
        allow_nan=False,
    )

    assert json.loads(serialized) == result.report


def test_detailed_analysis_no_input_mutation(
    sample_retail_data,
):
    original_df = sample_retail_data.copy(deep=True)

    analyze_dataframe_detailed(
        sample_retail_data
    )

    pd.testing.assert_frame_equal(
        sample_retail_data,
        original_df,
    )


def test_detailed_analysis_independent_dataframes(
    sample_retail_data,
):
    result = analyze_dataframe_detailed(
        sample_retail_data
    )

    original_validated = result.validated_df.copy(deep=True)
    original_classified = result.classified_df.copy(deep=True)

    result.cleaned_df["Quantity"] = -999

    pd.testing.assert_frame_equal(
        result.validated_df,
        original_validated,
    )

    pd.testing.assert_frame_equal(
        result.classified_df,
        original_classified,
    )


def test_detailed_analysis_no_console_output(
    sample_retail_data,
    capsys,
):
    analyze_dataframe_detailed(
        sample_retail_data
    )

    captured = capsys.readouterr()

    assert captured.out == ""
    assert captured.err == ""


def test_detailed_analysis_creates_no_files(
    sample_retail_data,
    tmp_path,
    monkeypatch,
):
    monkeypatch.chdir(tmp_path)

    analyze_dataframe_detailed(
        sample_retail_data
    )

    assert list(tmp_path.iterdir()) == []


def test_detailed_analysis_all_cancelled(
    sample_retail_data,
):
    df = sample_retail_data.copy()

    df["Invoice"] = [
        f"CINV{i}" for i in range(len(df))
    ]

    df["Quantity"] = -1
    df["Price"] = 10.0

    result = analyze_dataframe_detailed(df)

    assert len(result.validated_df) == 6
    assert len(result.classified_df) == 6
    assert result.cleaned_df.empty

    assert (
        result.report["sales_metrics"]["total_revenue"]
        == 0.0
    )

    json.dumps(result.report, allow_nan=False)

@pytest.mark.parametrize(
    "duration_field",
    [
        "validation_duration",
        "classification_duration",
        "quality_duration",
        "cleaning_duration",
        "analytics_duration",
        "total_duration",
    ],
)
def test_detailed_analysis_duration_values(
    sample_retail_data,
    duration_field,
):
    result = analyze_dataframe_detailed(
        sample_retail_data
    )

    duration = getattr(result, duration_field)

    assert isinstance(duration, float)
    assert duration >= 0.0
    assert duration < float("inf")


def test_detailed_analysis_total_duration(
    sample_retail_data,
):
    result = analyze_dataframe_detailed(
        sample_retail_data
    )

    measured_stages = (
        result.validation_duration
        + result.classification_duration
        + result.quality_duration
        + result.cleaning_duration
        + result.analytics_duration
    )

    assert result.total_duration >= measured_stages


def test_detailed_analysis_controlled_timing(
    sample_retail_data,
    monkeypatch,
):
    timestamps = iter([
        0.0,
        1.0, 3.0,
        4.0, 7.0,
        8.0, 12.0,
        13.0, 18.0,
        19.0, 25.0,
        27.0,
    ])

    monkeypatch.setattr(
        service_module,
        "perf_counter",
        lambda: next(timestamps),
    )

    result = analyze_dataframe_detailed(
        sample_retail_data
    )

    assert result.validation_duration == 2.0
    assert result.classification_duration == 3.0
    assert result.quality_duration == 4.0
    assert result.cleaning_duration == 5.0
    assert result.analytics_duration == 6.0
    assert result.total_duration == 27.0


def test_analyze_dataframe_delegates_once(
    sample_retail_data,
    monkeypatch,
):
    original_function = (
        service_module.analyze_dataframe_detailed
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
        service_module,
        "analyze_dataframe_detailed",
        tracked_analysis,
    )

    result = analyze_dataframe(
        sample_retail_data,
        source="retail.csv",
    )

    assert call_count == 1
    assert result["metadata"]["source"] == "retail.csv"
    assert result["sales_metrics"]["total_revenue"] == 100.0

SERVICE_COLUMN_ALIASES = {
    "Invoice": "Order ID",
    "StockCode": "Product Code",
    "Description": "Product Name",
    "Quantity": "Qty",
    "InvoiceDate": "Order Date",
    "Price": "Unit Price",
    "Customer ID": "Customer Code",
    "Country": "Country Name",
}


@pytest.mark.parametrize(
    "canonical, alias",
    SERVICE_COLUMN_ALIASES.items(),
)
def test_analyze_dataframe_column_alias(
    sample_retail_data,
    canonical,
    alias,
):
    df = sample_retail_data.rename(
        columns={canonical: alias}
    )

    expected = analyze_dataframe(sample_retail_data)
    actual = analyze_dataframe(df)

    for section in (
        "quality_metrics",
        "cleaning_metrics",
        "sales_metrics",
    ):
        assert actual[section] == expected[section]


def test_analyze_dataframe_all_aliases(
    sample_retail_data,
):
    df = sample_retail_data.rename(
        columns=SERVICE_COLUMN_ALIASES
    )

    expected = analyze_dataframe(sample_retail_data)
    actual = analyze_dataframe(df)

    for section in (
        "quality_metrics",
        "cleaning_metrics",
        "sales_metrics",
    ):
        assert actual[section] == expected[section]


def test_detailed_analysis_canonical_columns(
    sample_retail_data,
):
    df = sample_retail_data.rename(
        columns=SERVICE_COLUMN_ALIASES
    )

    result = analyze_dataframe_detailed(df)

    for column in SERVICE_COLUMN_ALIASES:
        assert column in result.validated_df.columns
        assert column in result.classified_df.columns
        assert column in result.cleaned_df.columns


def test_analyze_dataframe_alias_no_mutation(
    sample_retail_data,
):
    df = sample_retail_data.rename(
        columns=SERVICE_COLUMN_ALIASES
    )

    original = df.copy(deep=True)

    analyze_dataframe(df)

    pd.testing.assert_frame_equal(df, original)


@pytest.mark.parametrize(
    "extension",
    [".csv", ".xlsx"],
)
def test_analyze_file_all_aliases(
    sample_retail_data,
    tmp_path,
    extension,
):
    df = sample_retail_data.rename(
        columns=SERVICE_COLUMN_ALIASES
    )

    path = tmp_path / f"retail{extension}"

    if extension == ".csv":
        df.to_csv(path, index=False)
    else:
        df.to_excel(path, index=False)

    expected = analyze_dataframe(sample_retail_data)
    actual = analyze_file(path)

    for section in (
        "quality_metrics",
        "cleaning_metrics",
        "sales_metrics",
    ):
        assert actual[section] == expected[section]

    assert actual["metadata"]["source"] == path.name

    json.dumps(actual, allow_nan=False)


@pytest.mark.parametrize(
    "extension",
    [".csv", ".xlsx"],
)
def test_analyze_file_alias_leading_zeros(
    sample_retail_data,
    tmp_path,
    extension,
):
    df = sample_retail_data.iloc[:2].copy()

    df["Invoice"] = ["001", "1"]
    df["Customer ID"] = ["001", "1"]

    df = df.rename(columns=SERVICE_COLUMN_ALIASES)

    path = tmp_path / f"retail{extension}"

    if extension == ".csv":
        df.to_csv(path, index=False)
    else:
        df.to_excel(path, index=False)

    result = analyze_file(path)

    assert result["cleaning_metrics"]["cleaned_rows"] == 2
    assert result["sales_metrics"]["total_orders"] == 2
    assert result["sales_metrics"]["total_customers"] == 2
    assert result["sales_metrics"]["total_revenue"] == 40.0


def test_analyze_dataframe_rejects_alias_collision(
    sample_retail_data,
):
    df = sample_retail_data.copy()
    df["Order ID"] = df["Invoice"]

    with pytest.raises(
        ValueError,
        match="Duplicate column names",
    ):
        analyze_dataframe(df)


def test_analyze_dataframe_alias_missing_column(
    sample_retail_data,
):
    df = sample_retail_data.rename(
        columns=SERVICE_COLUMN_ALIASES
    ).drop(columns=["Unit Price"])

    with pytest.raises(
        ValueError,
        match="Missing required columns: Price",
    ):
        analyze_dataframe(df)


def test_analyze_dataframe_alias_invalid_quantity(
    sample_retail_data,
):
    df = sample_retail_data.rename(
        columns=SERVICE_COLUMN_ALIASES
    )

    df["Qty"] = df["Qty"].astype(object)
    df.loc[0, "Qty"] = "invalid"

    with pytest.raises(
        ValueError,
        match="Invalid numeric values in Quantity",
    ):
        analyze_dataframe(df)


def test_analyze_dataframe_alias_strict_json(
    sample_retail_data,
):
    df = sample_retail_data.rename(
        columns=SERVICE_COLUMN_ALIASES
    )

    result = analyze_dataframe(df)

    serialized = json.dumps(
        result,
        allow_nan=False,
    )

    assert json.loads(serialized) == result
    assert len(result["sales_metrics"]) == 27
