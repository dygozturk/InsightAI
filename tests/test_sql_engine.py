import pandas as pd
import pytest

from backend.analytics import (
    calculate_sales_metrics,
    calculate_product_rankings,
)

from backend.sql_engine import (
    execute_predefined_query,
    calculate_sql_sales_metrics,
    calculate_sql_product_rankings,
)

from backend.analysis_service import analyze_dataframe_detailed

def test_sql_row_count():
    df = pd.DataFrame({
        "Country": ["Turkey", "France", "Turkey"]
    })

    result = execute_predefined_query(df, "row_count")

    assert result["row_count"].iloc[0] == 3


def test_sql_empty_dataframe():
    df = pd.DataFrame({"Country": []})

    result = execute_predefined_query(df, "row_count")

    assert result["row_count"].iloc[0] == 0


def test_sql_country_row_counts():
    df = pd.DataFrame({
        "Country": ["Turkey", "France", "Turkey"]
    })

    result = execute_predefined_query(
        df,
        "country_row_counts",
    )

    assert result["Country"].tolist() == [
        "Turkey",
        "France",
    ]
    assert result["row_count"].tolist() == [2, 1]


def test_sql_unsupported_query():
    df = pd.DataFrame({"Country": ["Turkey"]})

    with pytest.raises(
        ValueError,
        match="Unsupported query name",
    ):
        execute_predefined_query(df, "unknown_query")

def test_sql_invalid_dataframe_type():
    with pytest.raises(
        TypeError,
        match="Input must be a pandas DataFrame",
    ):
        execute_predefined_query(
            ["Turkey", "France"],
            "row_count",
        )


def test_sql_dataframe_without_columns():
    df = pd.DataFrame()

    with pytest.raises(
        ValueError,
        match="DataFrame must contain columns",
    ):
        execute_predefined_query(df, "row_count")


def test_sql_invalid_query_name_type():
    df = pd.DataFrame({"Country": ["Turkey"]})

    with pytest.raises(
        TypeError,
        match="Query name must be a string",
    ):
        execute_predefined_query(df, 123)


def test_sql_missing_country_column():
    df = pd.DataFrame({"Revenue": [100, 200]})

    with pytest.raises(
        ValueError,
        match="Required column is missing: Country",
    ):
        execute_predefined_query(
            df,
            "country_row_counts",
        )


def test_sql_preserves_input_dataframe():
    df = pd.DataFrame({
        "Country": ["Turkey", "France", "Turkey"]
    })

    original = df.copy(deep=True)

    execute_predefined_query(
        df,
        "country_row_counts",
    )

    pd.testing.assert_frame_equal(df, original)


def test_sql_country_counts_tie_order():
    df = pd.DataFrame({
        "Country": ["Turkey", "France", "Germany"]
    })

    result = execute_predefined_query(
        df,
        "country_row_counts",
    )

    assert result["Country"].tolist() == [
        "France",
        "Germany",
        "Turkey",
    ]
    assert result["row_count"].tolist() == [1, 1, 1]

@pytest.mark.parametrize(
    "data",
    [
        {
            "Invoice": ["001", "001", "002"],
            "Quantity": [2, 1, 4],
            "Price": [3.50, 5.00, 3.50],
        },
        {
            "Invoice": [],
            "Quantity": [],
            "Price": [],
        },
        {
            "Invoice": [None, None],
            "Quantity": [2, 3],
            "Price": [10.0, 5.0],
        },
        {
            "Invoice": ["001", "002", "003"],
            "Quantity": [1, None, 3],
            "Price": [2.50, 4.00, None],
        },
    ],
    ids=[
        "normal_sales",
        "empty_dataset",
        "missing_invoices",
        "missing_numeric_values",
    ],
)
def test_sql_sales_metrics_parity(data):
    df = pd.DataFrame(data)

    pandas_result = calculate_sales_metrics(df)
    sql_result = calculate_sql_sales_metrics(df)

    assert sql_result == pytest.approx(pandas_result)


@pytest.mark.parametrize(
    "missing_column",
    ["Invoice", "Quantity", "Price"],
)
def test_sql_sales_metrics_missing_column(missing_column):
    df = pd.DataFrame({
        "Invoice": ["001"],
        "Quantity": [2],
        "Price": [10.0],
    })

    df = df.drop(columns=[missing_column])

    with pytest.raises(
        ValueError,
        match=f"Required column is missing: {missing_column}",
    ):
        calculate_sql_sales_metrics(df)

def test_sql_sales_metrics_expected_values():
    df = pd.DataFrame({
        "Invoice": ["001", "001", "002"],
        "Quantity": [2, 1, 4],
        "Price": [3.50, 5.00, 3.50],
    })

    result = calculate_sql_sales_metrics(df)

    assert result == {
        "total_revenue": 26.0,
        "total_orders": 2,
        "total_units_sold": 7,
        "average_order_value": 13.0,
        "average_items_per_order": 3.5,
    }


def test_sql_sales_metrics_rounding():
    df = pd.DataFrame({
        "Invoice": ["001", "002", "003"],
        "Quantity": [1, 1, 2],
        "Price": [0.10, 0.20, 0.30],
    })

    result = calculate_sql_sales_metrics(df)

    assert result["total_revenue"] == pytest.approx(0.9)
    assert result["average_order_value"] == pytest.approx(0.3)
    assert result["average_items_per_order"] == 1.33


def test_sql_sales_metrics_preserves_dataframe():
    df = pd.DataFrame({
        "Invoice": ["001", "002"],
        "Quantity": [2, 3],
        "Price": [10.0, 20.0],
    })

    original = df.copy(deep=True)

    calculate_sql_sales_metrics(df)

    pd.testing.assert_frame_equal(df, original)


def test_sql_rejects_unapproved_query_text():
    df = pd.DataFrame({"Country": ["Turkey"]})

    with pytest.raises(
        ValueError,
        match="Unsupported query name",
    ):
        execute_predefined_query(
            df,
            "SELECT * FROM sales",
        )


def test_sql_analysis_service_parity():
    df = pd.DataFrame({
        "Invoice": ["001", "001", "002"],
        "StockCode": ["85048", "22041", "85048"],
        "Description": ["Kalem", "Defter", "Kalem"],
        "Quantity": [2, 1, 4],
        "InvoiceDate": [
            "2009-12-01",
            "2009-12-01",
            "2009-12-02",
        ],
        "Price": [3.50, 5.00, 3.50],
        "Customer ID": ["101", "101", "102"],
        "Country": [
            "United Kingdom",
            "United Kingdom",
            "France",
        ],
    })

    analysis = analyze_dataframe_detailed(df)

    sql_result = calculate_sql_sales_metrics(
        analysis.cleaned_df
    )

    pandas_metrics = analysis.report["sales_metrics"]

    for metric, value in sql_result.items():
        assert value == pytest.approx(
            pandas_metrics[metric]
        )

@pytest.mark.parametrize("top_n", [1, 10])
def test_sql_product_rankings_parity(top_n):
    df = pd.DataFrame({
        "StockCode": ["85048", "22041", "85048"],
        "Description": ["Kalem", "Defter", "Kalem"],
        "Quantity": [2, 1, 4],
        "Price": [3.50, 5.00, 3.50],
    })

    expected = calculate_product_rankings(
        df,
        top_n=top_n,
    )

    actual = calculate_sql_product_rankings(
        df,
        top_n=top_n,
    )

    for key in expected:
        pd.testing.assert_frame_equal(
            actual[key],
            expected[key],
            check_dtype=False,
        )


def test_sql_product_rankings_description_parity():
    df = pd.DataFrame({
        "StockCode": ["85048", "85048", "22041", None, ""],
        "Description": [
            "",
            " Kalem ",
            "Defter",
            "Unknown",
            "Empty",
        ],
        "Quantity": [2, 4, 1, 100, 100],
        "Price": [3.50, 3.50, 5.00, 10.00, 10.00],
    })

    expected = calculate_product_rankings(df)
    actual = calculate_sql_product_rankings(df)

    for key in expected:
        pd.testing.assert_frame_equal(
            actual[key],
            expected[key],
            check_dtype=False,
        )

def test_sql_product_rankings_invalid_dataframe():
    with pytest.raises(
        TypeError,
        match="Input must be a pandas DataFrame",
    ):
        calculate_sql_product_rankings([])


@pytest.mark.parametrize(
    "missing_column",
    ["StockCode", "Description", "Quantity", "Price"],
)
def test_sql_product_rankings_missing_column(missing_column):
    df = pd.DataFrame({
        "StockCode": ["85048"],
        "Description": ["Kalem"],
        "Quantity": [2],
        "Price": [3.50],
    })

    df = df.drop(columns=[missing_column])

    with pytest.raises(
        ValueError,
        match=f"Missing required column: {missing_column}",
    ):
        calculate_sql_product_rankings(df)


@pytest.mark.parametrize("top_n", [0, -1, True, 1.5])
def test_sql_product_rankings_invalid_top_n(top_n):
    df = pd.DataFrame({
        "StockCode": ["85048"],
        "Description": ["Kalem"],
        "Quantity": [2],
        "Price": [3.50],
    })

    with pytest.raises(
        ValueError,
        match="top_n must be greater than 0",
    ):
        calculate_sql_product_rankings(
            df,
            top_n=top_n,
        )


def test_sql_product_rankings_fractional_quantity():
    df = pd.DataFrame({
        "StockCode": ["85048", "85048", "22041"],
        "Description": ["Kalem", "Kalem", "Defter"],
        "Quantity": [1.5, 2.5, 1.0],
        "Price": [3.50, 3.50, 5.00],
    })

    expected = calculate_product_rankings(df)
    actual = calculate_sql_product_rankings(df)

    for key in expected:
        pd.testing.assert_frame_equal(
            actual[key],
            expected[key],
            check_dtype=False,
        )


def test_sql_product_rankings_all_filtered():
    df = pd.DataFrame({
        "StockCode": [None, "", "   "],
        "Description": ["Unknown", "Empty", "Blank"],
        "Quantity": [1, 2, 3],
        "Price": [5.0, 10.0, 15.0],
    })

    result = calculate_sql_product_rankings(df)

    assert result["top_selling_products"].empty
    assert result["top_revenue_products"].empty


def test_sql_product_rankings_preserves_dataframe():
    df = pd.DataFrame({
        "StockCode": ["85048", "22041"],
        "Description": ["Kalem", "Defter"],
        "Quantity": [2, 3],
        "Price": [3.50, 5.00],
    })

    original = df.copy(deep=True)

    calculate_sql_product_rankings(df)

    pd.testing.assert_frame_equal(df, original)

def test_sql_product_rankings_preserves_identifiers():
    df = pd.DataFrame({
        "StockCode": ["001", "1"],
        "Description": ["Product A", "Product B"],
        "Quantity": [3, 2],
        "Price": [5.0, 10.0],
    })

    result = calculate_sql_product_rankings(df)

    assert result["top_selling_products"][
        "StockCode"
    ].tolist() == ["001", "1"]


def test_sql_product_rankings_tie_parity():
    df = pd.DataFrame({
        "StockCode": ["85048", "22041", "12345"],
        "Description": ["Kalem", "Defter", "Silgi"],
        "Quantity": [2, 2, 2],
        "Price": [5.0, 5.0, 5.0],
    })

    expected = calculate_product_rankings(df, top_n=2)
    actual = calculate_sql_product_rankings(df, top_n=2)

    for key in expected:
        pd.testing.assert_frame_equal(
            actual[key],
            expected[key],
            check_dtype=False,
        )


def test_sql_product_rankings_analysis_service_parity():
    df = pd.DataFrame({
        "Invoice": ["001", "001", "002"],
        "StockCode": ["85048", "22041", "85048"],
        "Description": ["Kalem", "Defter", "Kalem"],
        "Quantity": [2, 1, 4],
        "InvoiceDate": [
            "2009-12-01",
            "2009-12-01",
            "2009-12-02",
        ],
        "Price": [3.50, 5.00, 3.50],
        "Customer ID": ["101", "101", "102"],
        "Country": [
            "United Kingdom",
            "United Kingdom",
            "France",
        ],
    })

    analysis = analyze_dataframe_detailed(df)

    actual = calculate_sql_product_rankings(
        analysis.cleaned_df
    )

    expected = calculate_product_rankings(
        analysis.cleaned_df
    )

    for key in expected:
        pd.testing.assert_frame_equal(
            actual[key],
            expected[key],
            check_dtype=False,
        )
