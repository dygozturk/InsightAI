import pandas as pd
import pytest

from backend.analytics import (
    calculate_sales_metrics,
    calculate_product_rankings,
    calculate_customer_metrics,
    calculate_daily_metrics,
    calculate_monthly_metrics,
    calculate_time_series_coverage,
)

from backend.sql_engine import (
    execute_predefined_query,
    calculate_sql_sales_metrics,
    calculate_sql_product_rankings,
    calculate_sql_customer_metrics,
    calculate_sql_daily_metrics,
    calculate_sql_monthly_metrics,
    calculate_sql_time_series_coverage,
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

def test_customer_totals_query():

    df = pd.DataFrame({
        "Customer ID": ["101", "101", "102"],
        "Invoice": ["001", "002", "003"],
        "Quantity": [2, 3, 4],
        "Price": [5.0, 10.0, 2.5],
    })

    result = execute_predefined_query(
        df,
        "customer_totals",
    )

    assert result["Customer ID"].tolist() == [
        "101",
        "102",
    ]

    assert result["Orders"].tolist() == [2, 1]

    assert result["Revenue"].tolist() == [40.0, 10.0]

    assert result["Units"].tolist() == [5, 4]

def test_customer_totals_excludes_unknown_customers():

    df = pd.DataFrame({
        "Customer ID": ["101", "101", None],
        "Invoice": ["001", "001", "002"],
        "Quantity": [2, 3, 100],
        "Price": [5.0, 2.0, 10.0],
    })

    result = execute_predefined_query(
        df,
        "customer_totals",
    )

    assert len(result) == 1

    assert result.iloc[0]["Customer ID"] == "101"

    assert result.iloc[0]["Orders"] == 1

    assert result.iloc[0]["Revenue"] == 16.0

    assert result.iloc[0]["Units"] == 5
def test_customer_totals_no_known_customers():

    df = pd.DataFrame({
        "Customer ID": [None, None],
        "Invoice": ["001", "002"],
        "Quantity": [2, 3],
        "Price": [5.0, 10.0],
    })

    result = execute_predefined_query(
        df,
        "customer_totals",
    )

    assert result.empty

    assert result.columns.tolist() == [
        "Customer ID",
        "Orders",
        "Revenue",
        "Units",
    ]

def test_customer_summary_query():

    df = pd.DataFrame({
        "Customer ID": ["101", "102", None],
        "Invoice": ["001", "002", "003"],
        "Quantity": [2, 3, 4],
        "Price": [5.0, 10.0, 2.5],
    })

    result = execute_predefined_query(
        df,
        "customer_summary",
    ).iloc[0]

    assert result["total_rows"] == 3

    assert result["known_customer_rows"] == 2

    assert result["known_customer_orders"] == 2

    assert result["known_customer_revenue"] == 40.0

    assert result["known_customer_units"] == 5

    assert result["total_revenue"] == 50.0

def test_customer_summary_distinct_orders():

    df = pd.DataFrame({
        "Customer ID": ["101", "101", "102"],
        "Invoice": ["001", "001", "001"],
        "Quantity": [1, 2, 3],
        "Price": [10.0, 10.0, 10.0],
    })

    result = execute_predefined_query(
        df,
        "customer_summary",
    ).iloc[0]

    assert result["known_customer_rows"] == 3

    assert result["known_customer_orders"] == 1

    assert result["known_customer_revenue"] == 60.0

    assert result["known_customer_units"] == 6

def test_customer_summary_no_known_customers():

    df = pd.DataFrame({
        "Customer ID": [None, None],
        "Invoice": ["001", "002"],
        "Quantity": [2, 3],
        "Price": [5.0, 10.0],
    })

    result = execute_predefined_query(
        df,
        "customer_summary",
    ).iloc[0]

    assert result["total_rows"] == 2

    assert result["known_customer_rows"] == 0

    assert result["known_customer_orders"] == 0

    assert result["known_customer_revenue"] == 0.0

    assert result["known_customer_units"] == 0

    assert result["total_revenue"] == 40.0

def test_customer_summary_empty_dataframe():

    df = pd.DataFrame({
        "Customer ID": pd.Series(dtype="str"),
        "Invoice": pd.Series(dtype="str"),
        "Quantity": pd.Series(dtype="int64"),
        "Price": pd.Series(dtype="float64"),
    })

    result = execute_predefined_query(
        df,
        "customer_summary",
    ).iloc[0]

    assert result["total_rows"] == 0

    assert result["known_customer_rows"] == 0

    assert result["known_customer_orders"] == 0

    assert result["known_customer_revenue"] == 0.0

    assert result["known_customer_units"] == 0

    assert result["total_revenue"] == 0.0

def test_calculate_sql_customer_metrics():

    df = pd.DataFrame({
        "Customer ID": ["101", "101", "102", None],
        "Invoice": ["001", "002", "003", "004"],
        "Quantity": [2, 3, 4, 5],
        "Price": [5.0, 10.0, 2.5, 10.0],
    })

    result = calculate_sql_customer_metrics(df)

    assert result["total_customers"] == 2

    assert result["average_orders_per_customer"] == 1.5

    assert result["repeat_customers"] == 1

    assert result["repeat_customer_rate"] == 50.0

    assert result["average_revenue_per_customer"] == 25.0

    assert result["top_customer_revenue_share"] == 50.0

    assert result["average_units_per_customer"] == 4.5

    assert result["single_purchase_customers"] == 1

    assert result["single_purchase_customer_rate"] == 50.0

    assert result["customer_data_coverage"] == 75.0

    assert result["customer_revenue_coverage"] == 50.0

    top_customers = result["top_revenue_customers"]

    assert top_customers["Customer ID"].tolist() == [
        "101",
        "102",
    ]

    assert top_customers["Revenue"].tolist() == [
        40.0,
        10.0,
    ]

def test_calculate_sql_customer_metrics_top_n():

    df = pd.DataFrame({
        "Customer ID": ["101", "102", "103"],
        "Invoice": ["001", "002", "003"],
        "Quantity": [1, 2, 3],
        "Price": [10.0, 10.0, 10.0],
    })

    result = calculate_sql_customer_metrics(
        df,
        top_n=1,
    )

    top_customers = result["top_revenue_customers"]

    assert len(top_customers) == 1

    assert top_customers.iloc[0]["Customer ID"] == "103"

    assert top_customers.iloc[0]["Revenue"] == 30.0

    assert result["top_customer_revenue_share"] == 50.0

def test_calculate_sql_customer_metrics_preserves_input():

    df = pd.DataFrame({
        "Customer ID": ["101", "102"],
        "Invoice": ["001", "002"],
        "Quantity": [2, 3],
        "Price": [5.0, 10.0],
    })

    original = df.copy(deep=True)

    calculate_sql_customer_metrics(df)

    pd.testing.assert_frame_equal(
        df,
        original,
    )

def test_sql_customer_metrics_invalid_dataframe():

    with pytest.raises(
        TypeError,
        match="Input must be a pandas DataFrame",
    ):
        calculate_sql_customer_metrics([])

@pytest.mark.parametrize(
    "missing_column",
    ["Customer ID", "Invoice", "Quantity", "Price"],
)
def test_sql_customer_metrics_missing_columns(
    missing_column,
):

    df = pd.DataFrame({
        "Customer ID": ["101"],
        "Invoice": ["001"],
        "Quantity": [2],
        "Price": [5.0],
    })

    df = df.drop(columns=[missing_column])

    with pytest.raises(
        ValueError,
        match=f"Missing required column: {missing_column}",
    ):
        calculate_sql_customer_metrics(df)

@pytest.mark.parametrize(
    "top_n",
    [0, -1, True, False, 1.5, "2", None],
)
def test_sql_customer_metrics_invalid_top_n(top_n):

    df = pd.DataFrame({
        "Customer ID": ["101"],
        "Invoice": ["001"],
        "Quantity": [2],
        "Price": [5.0],
    })

    with pytest.raises(
        ValueError,
        match="top_n must be greater than 0",
    ):
        calculate_sql_customer_metrics(
            df,
            top_n=top_n,
        )

def test_sql_customer_metrics_empty_dataframe():

    df = pd.DataFrame({
        "Customer ID": pd.Series(dtype="str"),
        "Invoice": pd.Series(dtype="str"),
        "Quantity": pd.Series(dtype="int64"),
        "Price": pd.Series(dtype="float64"),
    })

    result = calculate_sql_customer_metrics(df)

    for key, value in result.items():

        if key == "top_revenue_customers":

            assert value.empty

            assert value.columns.tolist() == [
                "Customer ID",
                "Revenue",
            ]

        else:
            assert value == 0

def test_sql_customer_metrics_unknown_customers():

    df = pd.DataFrame({
        "Customer ID": [None, None],
        "Invoice": ["001", "002"],
        "Quantity": [2, 3],
        "Price": [5.0, 10.0],
    })

    result = calculate_sql_customer_metrics(df)

    assert result["total_customers"] == 0

    assert result["repeat_customers"] == 0

    assert result["single_purchase_customers"] == 0

    assert result["average_orders_per_customer"] == 0.0

    assert result["customer_data_coverage"] == 0.0

    assert result["customer_revenue_coverage"] == 0.0

    assert result["top_revenue_customers"].empty

@pytest.mark.parametrize(
    "total_revenue, expected_share, expected_coverage",
    [
        (100.0, 20.0, 30.0),
        (0.0, 0.0, 0.0),
    ],
)
def test_sql_customer_metrics_external_revenue(
    total_revenue,
    expected_share,
    expected_coverage,
):

    df = pd.DataFrame({
        "Customer ID": ["101", "102"],
        "Invoice": ["001", "002"],
        "Quantity": [1, 2],
        "Price": [10.0, 10.0],
    })

    result = calculate_sql_customer_metrics(
        df,
        top_n=1,
        total_revenue=total_revenue,
    )

    assert (
        result["top_customer_revenue_share"]
        == expected_share
    )

    assert (
        result["customer_revenue_coverage"]
        == expected_coverage
    )

def _assert_customer_metrics_parity(
    df,
    top_n=10,
    total_revenue=None,
):

    expected = calculate_customer_metrics(
        df,
        top_n=top_n,
        total_revenue=total_revenue,
    )

    actual = calculate_sql_customer_metrics(
        df,
        top_n=top_n,
        total_revenue=total_revenue,
    )

    assert actual.keys() == expected.keys()

    for key in expected:

        if key == "top_revenue_customers":

            pd.testing.assert_frame_equal(
                actual[key],
                expected[key],
            )

        else:

            assert actual[key] == expected[key], key

@pytest.mark.parametrize(
    "customer_dtype",
    ["string", "Int64", "float64", "category"],
)
def test_sql_customer_metrics_dtype_parity(
    customer_dtype,
):

    df = pd.DataFrame({
        "Customer ID": pd.Series(
            [101, 101, 102, 103, None],
            dtype=customer_dtype,
        ),
        "Invoice": [
            "001", "002", "002", "003", "004"
        ],
        "Quantity": [2, 3, 4, 1, 5],
        "Price": [5.0, 10.0, 2.5, 4.0, 10.0],
    })

    _assert_customer_metrics_parity(df)

@pytest.mark.parametrize(
    "top_n, total_revenue",
    [
        (1, None),
        (2, 200.0),
        (10, 0.0),
    ],
)
def test_sql_customer_metrics_parameter_parity(
    top_n,
    total_revenue,
):

    df = pd.DataFrame({
        "Customer ID": ["101", "101", "102", "103"],
        "Invoice": ["001", "002", "003", "004"],
        "Quantity": [2, 3, 4, 1],
        "Price": [5.25, 10.75, 2.5, 8.15],
    })

    _assert_customer_metrics_parity(
        df,
        top_n=top_n,
        total_revenue=total_revenue,
    )

def test_sql_customer_metrics_empty_parity():

    df = pd.DataFrame({
        "Customer ID": pd.Series(dtype="string"),
        "Invoice": pd.Series(dtype="string"),
        "Quantity": pd.Series(dtype="int64"),
        "Price": pd.Series(dtype="float64"),
    })

    _assert_customer_metrics_parity(df)

def test_sql_customer_metrics_unknown_parity():

    df = pd.DataFrame({
        "Customer ID": pd.Series(
            [None, None],
            dtype="string",
        ),
        "Invoice": ["001", "002"],
        "Quantity": [2, 3],
        "Price": [5.0, 10.0],
    })

    _assert_customer_metrics_parity(df)

def test_sql_customer_metrics_missing_invoice_parity():

    df = pd.DataFrame({
        "Customer ID": ["101", "101", "102"],
        "Invoice": ["001", None, None],
        "Quantity": [2, 3, 4],
        "Price": [5.0, 10.0, 2.5],
    })

    _assert_customer_metrics_parity(df)

def test_sql_customer_metrics_rounding_parity():

    df = pd.DataFrame({
        "Customer ID": ["101", "102", "103"],
        "Invoice": ["001", "002", "003"],
        "Quantity": [1, 1, 1],
        "Price": [10.003, 10.004, 5.555],
    })

    _assert_customer_metrics_parity(
        df,
        top_n=1,
    )

    result = calculate_sql_customer_metrics(
        df,
        top_n=1,
    )

    assert (
        result["top_revenue_customers"]
        .iloc[0]["Customer ID"] == "102"
    )

def test_sql_customer_metrics_analysis_service_parity():

    df = pd.DataFrame({
        "Invoice": ["001", "001", "002", "003"],
        "StockCode": ["85048", "22041", "85048", "22041"],
        "Description": ["Kalem", "Defter", "Kalem", "Defter"],
        "Quantity": [2, 1, 4, 3],
        "InvoiceDate": [
            "2009-12-01",
            "2009-12-01",
            "2009-12-02",
            "2009-12-03",
        ],
        "Price": [3.50, 5.00, 3.50, 5.00],
        "Customer ID": ["101", "101", "102", "101"],
        "Country": [
            "United Kingdom",
            "United Kingdom",
            "France",
            "United Kingdom",
        ],
    })

    analysis = analyze_dataframe_detailed(df)

    _assert_customer_metrics_parity(
        analysis.cleaned_df,
    )

    sales_metrics = calculate_sql_sales_metrics(
        analysis.cleaned_df
    )

    _assert_customer_metrics_parity(
        analysis.cleaned_df,
        total_revenue=sales_metrics["total_revenue"],
    )

def test_daily_totals_query():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2009-12-01 09:00:00",
            "2009-12-01 15:00:00",
            "2009-12-02 12:00:00",
            "2010-01-01 10:00:00",
        ]),
        "Invoice": ["001", "001", "001", "002"],
        "Quantity": [2, 3, 4, 1],
        "Price": [5.0, 2.0, 2.5, 20.0],
    })

    result = execute_predefined_query(
        df,
        "daily_totals",
    )

    assert result["Date"].dt.strftime(
        "%Y-%m-%d"
    ).tolist() == [
        "2009-12-01",
        "2009-12-02",
        "2010-01-01",
    ]

    assert result["Revenue"].tolist() == [
        16.0, 10.0, 20.0
    ]

    assert result["Orders"].tolist() == [1, 1, 1]

def test_monthly_totals_query():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2009-12-01",
            "2009-12-01",
            "2009-12-02",
            "2010-01-01",
        ]),
        "Invoice": ["001", "001", "001", "002"],
        "Quantity": [2, 3, 4, 1],
        "Price": [5.0, 2.0, 2.5, 20.0],
    })

    result = execute_predefined_query(
        df,
        "monthly_totals",
    )

    assert result["Month"].dt.strftime(
        "%Y-%m"
    ).tolist() == [
        "2009-12",
        "2010-01",
    ]

    assert result["Revenue"].tolist() == [26.0, 20.0]

    assert result["Orders"].tolist() == [1, 1]

    assert result["Units"].tolist() == [9, 1]

@pytest.mark.parametrize(
    "query_name",
    ["daily_totals", "monthly_totals"],
)
def test_time_series_queries_missing_values(query_name):

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2009-12-01",
            "2009-12-01",
            None,
        ]),
        "Invoice": ["001", None, "002"],
        "Quantity": [2, 3, 9],
        "Price": [5.0, 10.0, 100.0],
    })

    result = execute_predefined_query(
        df,
        query_name,
    )

    assert len(result) == 1

    assert result.iloc[0]["Revenue"] == 40.0

    assert result.iloc[0]["Orders"] == 1

@pytest.mark.parametrize(
    "query_name",
    ["daily_totals", "monthly_totals"],
)
def test_time_series_queries_empty_dataframe(
    query_name,
):

    df = pd.DataFrame({
        "InvoiceDate": pd.Series(dtype="datetime64[ns]"),
        "Invoice": pd.Series(dtype="string"),
        "Quantity": pd.Series(dtype="int64"),
        "Price": pd.Series(dtype="float64"),
    })

    result = execute_predefined_query(
        df,
        query_name,
    )

    assert result.empty

def test_calculate_sql_daily_metrics():

    df = pd.DataFrame({
        "InvoiceDate": [
            "2009-12-01",
            "2009-12-01",
            "2009-12-02",
        ],
        "Invoice": ["001", "001", "002"],
        "Quantity": [2, 3, 4],
        "Price": [5.0, 2.0, 2.5],
    })

    result = calculate_sql_daily_metrics(df)

    assert list(result.keys()) == [
        "daily_revenue",
        "daily_orders",
    ]

    assert result["daily_revenue"]["Revenue"].tolist() == [
        16.0,
        10.0,
    ]

    assert result["daily_orders"]["Orders"].tolist() == [
        1,
        1,
    ]

@pytest.mark.parametrize(
    "date_type",
    ["string", "datetime", "timezone"],
)
def test_sql_daily_metrics_date_type_parity(date_type):

    dates = pd.Series([
        "2009-12-01 09:00:00",
        "2009-12-01 15:00:00",
        "2009-12-02 00:30:00",
    ])

    if date_type == "datetime":

        dates = pd.to_datetime(dates)

    elif date_type == "timezone":

        dates = (
            pd.to_datetime(dates)
            .dt.tz_localize("Europe/Istanbul")
        )

    df = pd.DataFrame({
        "InvoiceDate": dates,
        "Invoice": ["001", "001", "002"],
        "Quantity": [2, 3, 4],
        "Price": [5.0, 2.0, 2.5],
    })

    original = df.copy(deep=True)

    expected = calculate_daily_metrics(df)

    actual = calculate_sql_daily_metrics(df)

    assert actual.keys() == expected.keys()

    for key in expected:

        pd.testing.assert_frame_equal(
            actual[key],
            expected[key],
        )

    pd.testing.assert_frame_equal(
        df,
        original,
    )

@pytest.mark.parametrize(
    "dates",
    [[], [None, None]],
)
def test_sql_daily_metrics_empty_parity(dates):

    size = len(dates)

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime(
            pd.Series(dates, dtype="object")
        ),
        "Invoice": pd.Series(
            ["001"] * size,
            dtype="string",
        ),
        "Quantity": pd.Series(
            [2] * size,
            dtype="int64",
        ),
        "Price": pd.Series(
            [5.0] * size,
            dtype="float64",
        ),
    })

    expected = calculate_daily_metrics(df)

    actual = calculate_sql_daily_metrics(df)

    for key in expected:

        pd.testing.assert_frame_equal(
            actual[key],
            expected[key],
        )

def test_sql_daily_metrics_invalid_date():

    df = pd.DataFrame({
        "InvoiceDate": ["invalid-date"],
        "Invoice": ["001"],
        "Quantity": [2],
        "Price": [5.0],
    })

    with pytest.raises(ValueError):

        calculate_sql_daily_metrics(df)

def test_calculate_sql_monthly_metrics():

    df = pd.DataFrame({
        "InvoiceDate": [
            "2009-12-01",
            "2009-12-15",
            "2010-01-01",
        ],
        "Invoice": ["001", "002", "003"],
        "Quantity": [2, 3, 4],
        "Price": [5.0, 10.0, 2.5],
    })

    result = calculate_sql_monthly_metrics(df)

    assert result["monthly_revenue"]["Revenue"].tolist() == [
        40.0, 10.0
    ]

    assert result["monthly_orders"]["Orders"].tolist() == [
        2, 1
    ]

    assert result["monthly_units_sold"]["Units"].tolist() == [
        5, 4
    ]

    assert result["monthly_aov"]["AOV"].tolist() == [
        20.0, 10.0
    ]

@pytest.mark.parametrize(
    "date_type",
    ["string", "datetime"],
)
@pytest.mark.parametrize(
    "quantity_dtype",
    ["int64", "float64"],
)
def test_sql_monthly_metrics_dtype_parity(
    date_type,
    quantity_dtype,
):

    dates = pd.Series([
        "2009-12-01",
        "2009-12-15",
        "2010-01-01",
    ])

    if date_type == "datetime":
        dates = pd.to_datetime(dates)

    df = pd.DataFrame({
        "InvoiceDate": dates,
        "Invoice": ["001", "002", "003"],
        "Quantity": pd.Series(
            [2, 3, 4],
            dtype=quantity_dtype,
        ),
        "Price": [5.25, 10.75, 2.5],
    })

    original = df.copy(deep=True)

    expected = calculate_monthly_metrics(
        df,
        partial_months=[],
    )

    actual = calculate_sql_monthly_metrics(df)

    for key in (
        "monthly_revenue",
        "monthly_orders",
        "monthly_units_sold",
        "monthly_aov",
    ):

        pd.testing.assert_frame_equal(
            actual[key],
            expected[key],
        )

    pd.testing.assert_frame_equal(df, original)

@pytest.mark.parametrize(
    "dates",
    [[], [None, None]],
)
def test_sql_monthly_metrics_empty_parity(dates):

    size = len(dates)

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime(
            pd.Series(dates, dtype="object")
        ),
        "Invoice": pd.Series(
            ["001"] * size,
            dtype="string",
        ),
        "Quantity": pd.Series(
            [2] * size,
            dtype="int64",
        ),
        "Price": pd.Series(
            [5.0] * size,
            dtype="float64",
        ),
    })

    expected = calculate_monthly_metrics(
        df,
        partial_months=[],
    )

    actual = calculate_sql_monthly_metrics(df)

    for key in (
        "monthly_revenue",
        "monthly_orders",
        "monthly_units_sold",
        "monthly_aov",
    ):

        pd.testing.assert_frame_equal(
            actual[key],
            expected[key],
        )

def test_sql_monthly_metrics_zero_orders():

    df = pd.DataFrame({
        "InvoiceDate": ["2009-12-01", "2009-12-02"],
        "Invoice": [None, None],
        "Quantity": [2, 3],
        "Price": [5.0, 10.0],
    })

    result = calculate_sql_monthly_metrics(df)

    assert result["monthly_revenue"].iloc[0]["Revenue"] == 40.0

    assert result["monthly_orders"].iloc[0]["Orders"] == 0

    assert result["monthly_aov"].iloc[0]["AOV"] == 0.0

def test_sql_time_series_invalid_dataframe():

    with pytest.raises(
        TypeError,
        match="Input must be a pandas DataFrame",
    ):

        calculate_sql_daily_metrics([])

@pytest.mark.parametrize(
    "missing_column",
    ["InvoiceDate", "Invoice", "Quantity", "Price"],
)
def test_sql_time_series_missing_columns(
    missing_column,
):

    df = pd.DataFrame({
        "InvoiceDate": ["2009-12-01"],
        "Invoice": ["001"],
        "Quantity": [2],
        "Price": [5.0],
    })

    df = df.drop(columns=[missing_column])

    with pytest.raises(
        ValueError,
        match=f"Missing required column: {missing_column}",
    ):

        calculate_sql_monthly_metrics(df)

def test_sql_monthly_growth_statuses():

    df = pd.DataFrame({
        "InvoiceDate": [
            "2010-01-15",
            "2010-02-15",
            "2010-04-15",
            "2010-05-15",
            "2010-06-15",
        ],
        "Invoice": ["001", "002", "003", "004", "005"],
        "Quantity": [1, 1, 1, 1, 1],
        "Price": [100.0, 150.0, 0.0, 100.0, 50.0],
    })

    result = calculate_sql_monthly_metrics(
        df,
        partial_months=["2010-05"],
    )

    growth = result["monthly_revenue_growth"]

    assert growth["GrowthStatus"].tolist() == [
        "no_previous_month",
        "comparable",
        "missing_previous_month",
        "zero_previous_revenue",
        "partial_period",
    ]

    assert growth["IsComparable"].tolist() == [
        False,
        True,
        False,
        False,
        False,
    ]

    assert pd.isna(growth.iloc[0]["GrowthRate"])

    assert growth.iloc[1]["GrowthRate"] == 50.0

    assert pd.isna(growth.iloc[2]["GrowthRate"])

    assert pd.isna(growth.iloc[3]["GrowthRate"])

    assert growth.iloc[4]["GrowthRate"] == -50.0

@pytest.mark.parametrize(
    "partial_months",
    [
        [],
        ["2010-02"],
        ["2010-01"],
        None,
    ],
)
def test_sql_monthly_growth_parity(partial_months):

    df = pd.DataFrame({
        "InvoiceDate": [
            "2010-01-15",
            "2010-02-15",
            "2010-04-15",
            "2010-05-15",
            "2010-06-15",
        ],
        "Invoice": ["001", "002", "003", "004", "005"],
        "Quantity": [1, 1, 1, 1, 1],
        "Price": [100.0, 150.0, 0.0, 100.0, 50.0],
    })

    expected = calculate_monthly_metrics(
        df,
        partial_months=partial_months,
    )

    actual = calculate_sql_monthly_metrics(
        df,
        partial_months=partial_months,
    )

    assert actual.keys() == expected.keys()

    for key in expected:

        pd.testing.assert_frame_equal(
            actual[key],
            expected[key],
        )

def test_sql_monthly_growth_before_rounding():

    df = pd.DataFrame({
        "InvoiceDate": ["2010-01-15", "2010-02-15"],
        "Invoice": ["001", "002"],
        "Quantity": [1, 1],
        "Price": [0.004, 0.006],
    })

    result = calculate_sql_monthly_metrics(
        df,
        partial_months=[],
    )

    growth = result["monthly_revenue_growth"]

    assert growth.iloc[1]["GrowthRate"] == 50.0

    assert growth.iloc[1]["GrowthStatus"] == "comparable"

@pytest.mark.parametrize(
    "dates",
    [[], [None, None]],
)
def test_sql_monthly_growth_empty_parity(dates):

    size = len(dates)

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime(
            pd.Series(dates, dtype="object")
        ),
        "Invoice": pd.Series(
            ["001"] * size,
            dtype="string",
        ),
        "Quantity": pd.Series(
            [2] * size,
            dtype="int64",
        ),
        "Price": pd.Series(
            [5.0] * size,
            dtype="float64",
        ),
    })

    expected = calculate_monthly_metrics(df)

    actual = calculate_sql_monthly_metrics(df)

    assert actual.keys() == expected.keys()

    for key in expected:

        pd.testing.assert_frame_equal(
            actual[key],
            expected[key],
        )

def test_sql_time_series_analysis_service_parity():

    df = pd.DataFrame({
        "Invoice": ["001", "002", "003", "004"],
        "StockCode": ["85048", "22041", "85048", "22041"],
        "Description": ["Kalem", "Defter", "Kalem", "Defter"],
        "Quantity": [2, 3, 4, 5],
        "InvoiceDate": [
            "2009-12-01",
            "2009-12-31",
            "2010-01-01",
            "2010-01-31",
        ],
        "Price": [3.50, 5.00, 3.50, 5.00],
        "Customer ID": ["101", "102", "101", "102"],
        "Country": ["France"] * 4,
    })

    analysis = analyze_dataframe_detailed(df)

    cleaned_df = analysis.cleaned_df

    expected_daily = calculate_daily_metrics(
        cleaned_df
    )

    actual_daily = calculate_sql_daily_metrics(
        cleaned_df
    )

    assert actual_daily.keys() == expected_daily.keys()

    for key in expected_daily:

        pd.testing.assert_frame_equal(
            actual_daily[key],
            expected_daily[key],
        )

    expected_monthly = calculate_monthly_metrics(
        cleaned_df
    )

    actual_monthly = calculate_sql_monthly_metrics(
        cleaned_df
    )

    assert actual_monthly.keys() == expected_monthly.keys()

    for key in expected_monthly:

        pd.testing.assert_frame_equal(
            actual_monthly[key],
            expected_monthly[key],
        )

def test_time_series_coverage_query():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2009-12-15",
            "2010-02-15",
            None,
        ]),
    })

    result = execute_predefined_query(
        df,
        "time_series_coverage",
    )

    assert result["Month"].dt.strftime(
        "%Y-%m"
    ).tolist() == [
        "2009-12",
        "2010-01",
        "2010-02",
    ]

    assert result["IsObserved"].tolist() == [
        True,
        False,
        True,
    ]

    assert result["IsPartial"].tolist() == [
        True,
        False,
        True,
    ]

    assert result.iloc[0]["StartDate"] == pd.Timestamp(
        "2009-12-15"
    )

    assert result.iloc[0]["EndDate"] == pd.Timestamp(
        "2010-02-15"
    )

@pytest.mark.parametrize(
    "start_date, end_date, expected_partial",
    [
        ("2012-02-01", "2012-02-29", False),
        ("2012-02-02", "2012-02-29", True),
        ("2012-02-01", "2012-02-28", True),
        ("2012-02-02", "2012-02-28", True),
    ],
)
def test_time_series_coverage_boundary_months(
    start_date,
    end_date,
    expected_partial,
):

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            start_date,
            end_date,
        ]),
    })

    result = execute_predefined_query(
        df,
        "time_series_coverage",
    )

    assert len(result) == 1

    assert result["IsObserved"].tolist() == [True]

    assert result["IsPartial"].tolist() == [
        expected_partial
    ]

@pytest.mark.parametrize(
    "dates",
    [[], [None, None]],
)
def test_time_series_coverage_query_empty(dates):

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime(
            pd.Series(dates, dtype="object")
        ),
    })

    result = execute_predefined_query(
        df,
        "time_series_coverage",
    )

    assert result.empty

    assert result.columns.tolist() == [
        "Month",
        "IsObserved",
        "StartDate",
        "EndDate",
        "IsPartial",
    ]

def test_calculate_sql_time_series_coverage():

    df = pd.DataFrame({
        "InvoiceDate": [
            "2009-12-15",
            "2010-02-15",
            None,
        ],
    })

    result = calculate_sql_time_series_coverage(df)

    assert result == {
        "start_date": "2009-12-15",
        "end_date": "2010-02-15",
        "observed_months": 2,
        "expected_months": 3,
        "missing_month_count": 1,
        "missing_months": ["2010-01"],
        "monthly_coverage_rate": 66.67,
        "partial_month_count": 2,
        "partial_months": [
            "2009-12",
            "2010-02",
        ],
    }

@pytest.mark.parametrize(
    "dates",
    [
        ["2010-01-01", "2010-02-28"],
        ["2009-12-15", "2010-02-15"],
        ["2012-02-01", "2012-02-29"],
        ["2012-02-02", "2012-02-28"],
        ["2012-02-02"],
        [],
        [None, None],
        [
            "2010-02-10",
            "2010-01-01",
            "2010-02-10",
            None,
        ],
    ],
)
def test_sql_time_series_coverage_parity(dates):

    df = pd.DataFrame({
        "InvoiceDate": pd.Series(
            dates,
            dtype="string",
        ),
    })

    original = df.copy(deep=True)

    expected = calculate_time_series_coverage(df)

    actual = calculate_sql_time_series_coverage(df)

    assert actual == expected

    pd.testing.assert_frame_equal(
        df,
        original,
    )

def test_sql_time_series_coverage_invalid_dataframe():

    with pytest.raises(
        TypeError,
        match="Input must be a pandas DataFrame",
    ):

        calculate_sql_time_series_coverage([])

def test_sql_time_series_coverage_missing_column():

    df = pd.DataFrame({
        "Quantity": [1, 2],
    })

    with pytest.raises(
        ValueError,
        match="Missing required column: InvoiceDate",
    ):

        calculate_sql_time_series_coverage(df)

def test_sql_time_series_coverage_invalid_date():

    df = pd.DataFrame({
        "InvoiceDate": ["invalid-date"],
    })

    with pytest.raises(ValueError):

        calculate_sql_time_series_coverage(df)
