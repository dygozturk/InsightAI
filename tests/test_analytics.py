import pandas as pd
import pytest
import json

from backend.analytics import (
    calculate_total_revenue,
    calculate_average_order_value,
    calculate_total_orders,
    get_top_selling_products,
    get_top_revenue_products,
    generate_sales_summary,
    calculate_total_units_sold,
    calculate_average_items_per_order,
    calculate_total_customers,
    calculate_average_orders_per_customer,
    calculate_repeat_customers,
    calculate_repeat_customer_rate,
    calculate_average_revenue_per_customer,
    get_top_revenue_customers,
    calculate_top_customer_revenue_share,
    calculate_average_units_per_customer,
    calculate_single_purchase_customers,
    calculate_single_purchase_customer_rate,
    calculate_daily_revenue,
    calculate_monthly_revenue,
    calculate_monthly_orders,
    calculate_daily_orders,
    calculate_monthly_average_order_value,
    calculate_monthly_units_sold,
    calculate_monthly_revenue_growth,
    dataframe_to_records,
    filter_product_records,
    get_product_descriptions,
    calculate_customer_data_coverage,
    calculate_customer_revenue_coverage,
    detect_missing_months,
    calculate_time_series_coverage,
    detect_partial_boundary_months,
    calculate_monthly_growth_reliability,
    calculate_product_rankings,
    calculate_customer_metrics,
    calculate_monthly_metrics,
    calculate_daily_metrics,
    calculate_sales_metrics
)


def test_calculate_total_revenue():

    df = pd.DataFrame({
        "Quantity": [2, 3, 1],
        "Price": [10.0, 15.0, 30.0]
    })

    result = calculate_total_revenue(df)

    assert result == 95.0

def test_calculate_average_order_value():

    df = pd.DataFrame({
        "Invoice": ["1001", "1001", "1002"],
        "Quantity": [2, 1, 3],
        "Price": [10.0, 20.0, 15.0]
    })

    result = calculate_average_order_value(df)

    assert result == 42.5

def test_average_order_value_empty_dataframe():

    df = pd.DataFrame({
        "Invoice": [],
        "Quantity": [],
        "Price": []
    })

    result = calculate_average_order_value(df)

    assert result == 0.0

def test_average_order_value_missing_column():

    df = pd.DataFrame({
        "Invoice": ["1001"],
        "Quantity": [2]
    })

    with pytest.raises(ValueError):
        calculate_average_order_value(df)

def test_calculate_total_orders():

    df = pd.DataFrame({
        "Invoice": ["1001", "1001", "1002", "1003", "1003"]
    })

    result = calculate_total_orders(df)

    assert result == 3

def test_calculate_total_orders_missing_column():

    df = pd.DataFrame({
        "Quantity": [2, 3, 1]
    })

    import pytest

    with pytest.raises(ValueError):
        calculate_total_orders(df)

def test_get_top_selling_products():

    df = pd.DataFrame({
        "StockCode": ["A01", "B02", "A01", "C03", "B02"],
        "Description": ["Kalem", "Defter", "Kalem", "Silgi", "Defter"],
        "Quantity": [5, 3, 7, 2, 4]
    })

    result = get_top_selling_products(df, top_n=2)

    assert len(result) == 2

    assert result.iloc[0]["StockCode"] == "A01"
    assert result.iloc[0]["Quantity"] == 12

    assert result.iloc[1]["StockCode"] == "B02"
    assert result.iloc[1]["Quantity"] == 7

def test_get_top_selling_products_invalid_top_n():

    df = pd.DataFrame({
        "StockCode": ["A01", "B02"],
        "Description": ["Kalem", "Defter"],
        "Quantity": [5, 3]
    })

    import pytest

    with pytest.raises(ValueError):
        get_top_selling_products(df, top_n=0)

def test_get_top_selling_products_missing_column():

    df = pd.DataFrame({
        "StockCode": ["A01", "B02"],
        "Quantity": [5, 3]
    })

    import pytest

    with pytest.raises(ValueError):
        get_top_selling_products(df)

def test_get_top_selling_products_empty_dataframe():

    df = pd.DataFrame({
        "StockCode": [],
        "Description": [],
        "Quantity": []
    })

    result = get_top_selling_products(df, top_n=10)

    assert result.empty
    assert len(result) == 0

def test_get_top_selling_products_top_n_exceeds_products():

    df = pd.DataFrame({
        "StockCode": ["A01", "B02", "C03"],
        "Description": ["Kalem", "Defter", "Silgi"],
        "Quantity": [5, 10, 3]
    })

    result = get_top_selling_products(df, top_n=10)

    assert len(result) == 3
    assert result.iloc[0]["StockCode"] == "B02"
    assert result.iloc[0]["Quantity"] == 10

def test_get_top_selling_products_missing_description():

    df = pd.DataFrame({
        "StockCode": ["A01", "B02", "A01"],
        "Description": [None, "Defter", None],
        "Quantity": [5, 3, 7]
    })

    result = get_top_selling_products(df, top_n=10)

    assert len(result) == 2
    assert result.iloc[0]["StockCode"] == "A01"
    assert result.iloc[0]["Quantity"] == 12
    assert pd.isna(result.iloc[0]["Description"])

def test_get_top_selling_products_descending_order():

    df = pd.DataFrame({
        "StockCode": ["A01", "B02", "C03", "D04"],
        "Description": ["Kalem", "Defter", "Silgi", "Kitap"],
        "Quantity": [10, 50, 5, 25]
    })

    result = get_top_selling_products(df, top_n=4)

    quantities = result["Quantity"].tolist()

    assert quantities == [50, 25, 10, 5]

def test_get_top_revenue_products():

    df = pd.DataFrame({
        "StockCode": ["A01", "B02", "A01", "C03"],
        "Description": ["Kalem", "Defter", "Kalem", "Silgi"],
        "Quantity": [5, 2, 3, 10],
        "Price": [10.0, 50.0, 10.0, 5.0]
    })

    result = get_top_revenue_products(df, top_n=2)

    assert len(result) == 2

    assert result.iloc[0]["StockCode"] == "B02"
    assert result.iloc[0]["Revenue"] == 100.0

    assert result.iloc[1]["StockCode"] == "A01"
    assert result.iloc[1]["Revenue"] == 80.0

def test_get_top_revenue_products_missing_column():

    df = pd.DataFrame({
        "StockCode": ["A01", "B02"],
        "Description": ["Kalem", "Defter"],
        "Quantity": [5, 2]
    })

    with pytest.raises(ValueError, match="Eksik sutun: Price"):
        get_top_revenue_products(df)

@pytest.mark.parametrize(
    "invalid_top_n",
    [0, -1, 2.5, "5", None, True]
)
def test_get_top_revenue_products_invalid_top_n(invalid_top_n):

    df = pd.DataFrame({
        "StockCode": ["A01"],
        "Description": ["Kalem"],
        "Quantity": [5],
        "Price": [10.0]
    })

    with pytest.raises(ValueError, match="top_n pozitif bir tam sayi olmalidir"):
        get_top_revenue_products(df, top_n=invalid_top_n)

def test_get_top_revenue_products_empty_dataframe():

    df = pd.DataFrame(columns=[
        "StockCode",
        "Description",
        "Quantity",
        "Price"
    ])

    result = get_top_revenue_products(df)

    assert result.empty
    assert "Revenue" in result.columns
    assert len(result) == 0

def test_get_top_revenue_products_does_not_modify_original():

    df = pd.DataFrame({
        "StockCode": ["A01", "B02"],
        "Description": ["Kalem", "Defter"],
        "Quantity": [5, 2],
        "Price": [10.0, 50.0]
    })

    original_df = df.copy(deep=True)

    get_top_revenue_products(df)

    pd.testing.assert_frame_equal(df, original_df)

    assert "Revenue" not in df.columns

def test_generate_sales_summary():

    df = pd.DataFrame({
        "Invoice": ["INV001", "INV001", "INV002"],
        "Customer ID": [101, 101, 102],
        "StockCode": ["A01", "B02", "A01"],
        "Description": ["Kalem", "Defter", "Kalem"],
        "Quantity": [2, 1, 3],
        "Price": [10.0, 50.0, 10.0],
        "InvoiceDate": pd.to_datetime([
            "2009-12-01 09:30:00",
            "2009-12-01 09:30:00",
            "2009-12-02 11:20:00"
        ])
    })

    result = generate_sales_summary(df)

    assert isinstance(result, dict)

    assert result["total_revenue"] == 100.0
    assert result["average_order_value"] == 50.0
    assert result["total_orders"] == 2

    assert len(result["top_revenue_products"]) == 2

    assert result["top_revenue_products"][0]["StockCode"] == "A01"
    assert result["top_revenue_products"][0]["Revenue"] == 50.0

def test_generate_sales_summary_json_serializable():

    df = pd.DataFrame({
        "Invoice": ["INV001", "INV002"],
        "Customer ID": [101, 102],
        "StockCode": ["A01", "B02"],
        "Description": ["Kalem", "Defter"],
        "Quantity": [5, 2],
        "Price": [10.0, 25.0],
        "InvoiceDate": pd.to_datetime(["2009-12-01"] * 2)
    })

    summary = generate_sales_summary(df)

    json_output = json.dumps(summary, allow_nan=False)

    assert isinstance(json_output, str)

    parsed_summary = json.loads(json_output)

    assert parsed_summary["total_revenue"] == 100.0
    assert len(parsed_summary["top_revenue_products"]) == 2

def test_generate_sales_summary_metrics_consistency():

    df = pd.DataFrame({
        "Invoice": ["INV001", "INV001", "INV002"],
        "Customer ID": [101, 101, 102],
        "StockCode": ["A01", "B02", "C03"],
        "Description": ["Kalem", "Defter", "Silgi"],
        "Quantity": [2, 1, 4],
        "Price": [10.0, 50.0, 5.0],
        "InvoiceDate": pd.to_datetime(["2009-12-01"] * 3),
    })

    summary = generate_sales_summary(df)

    expected_average = round(
        summary["total_revenue"] / summary["total_orders"],
        2
    )

    assert summary["average_order_value"] == expected_average

def test_generate_sales_summary_empty_dataframe():

    df = pd.DataFrame(columns=[
        "Invoice",
        "Customer ID",
        "StockCode",
        "Description",
        "Quantity",
        "Price",
        "InvoiceDate"
    ])

    summary = generate_sales_summary(df)

    assert summary["total_revenue"] == 0.0
    assert summary["average_order_value"] == 0.0
    assert summary["total_orders"] == 0
    assert summary["top_revenue_products"] == []

def test_generate_sales_summary_does_not_modify_original():

    df = pd.DataFrame({
        "Invoice": ["INV001", "INV002"],
        "Customer ID": [101, 102],
        "StockCode": ["A01", "B02"],
        "Description": ["Kalem", "Defter"],
        "Quantity": [5, 2],
        "Price": [10.0, 25.0],
        "InvoiceDate": pd.to_datetime(["2009-12-01"] * 2)
    })

    original_df = df.copy(deep=True)

    generate_sales_summary(df)

    pd.testing.assert_frame_equal(df, original_df)

def test_generate_sales_summary_schema():

    df = pd.DataFrame({
        "Invoice": ["INV001", "INV002"],
        "Customer ID": [101, 102],
        "StockCode": ["A01", "B02"],
        "Description": ["Kalem", "Defter"],
        "Quantity": [5, 2],
        "Price": [10.0, 25.0],
        "InvoiceDate": pd.to_datetime(["2009-12-01"] * 2)
    })

    summary = generate_sales_summary(df)

    expected_keys = {
        "total_revenue",
        "total_customers",
        "average_order_value",
        "total_orders",
        "top_revenue_products",
        "total_units_sold",
        "average_items_per_order",
        "average_orders_per_customer",
        "repeat_customers",
        "repeat_customer_rate",
        "average_revenue_per_customer",
        "top_revenue_customers",
        "top_customer_revenue_share",
        "average_units_per_customer",
        "single_purchase_customers",
        "single_purchase_customer_rate",
        "daily_revenue",
        "monthly_revenue",
        "monthly_orders",
        "daily_orders",
        "monthly_aov",
        "monthly_units_sold",
        "monthly_revenue_growth",
        "customer_data_coverage",
        "customer_revenue_coverage",
        "time_series_coverage",
        "top_selling_products",
    }

    expected_coverage_keys = {
    "start_date",
        "end_date",
        "observed_months",
        "expected_months",
        "missing_month_count",
        "missing_months",
        "monthly_coverage_rate",
        "partial_month_count",
        "partial_months"
    }

    assert set(
        summary["time_series_coverage"].keys()
    ) == expected_coverage_keys

    assert set(summary.keys()) == expected_keys

    assert isinstance(summary["total_revenue"], float)
    assert isinstance(summary["average_order_value"], float)
    assert isinstance(summary["total_orders"], int)
    assert isinstance(summary["top_revenue_products"], list)
    assert isinstance(summary["total_units_sold"], int)
    assert summary["total_units_sold"] == 7
    assert "average_items_per_order" in summary
    assert isinstance(summary["average_items_per_order"], float)
    assert "total_customers" in summary
    assert isinstance(summary["total_customers"], int)
    assert summary["total_customers"] == 2
    assert "average_orders_per_customer" in summary
    assert isinstance(summary["average_orders_per_customer"], float)
    assert isinstance(summary["repeat_customers"], int)
    assert isinstance(summary["repeat_customer_rate"], float)
    assert isinstance(summary["average_revenue_per_customer"], float)
    assert isinstance(summary["average_units_per_customer"], float)
    assert isinstance(summary["single_purchase_customers"], int)
    assert isinstance(summary["single_purchase_customer_rate"], float)
    assert isinstance(summary["daily_revenue"], list)
    assert isinstance(summary["monthly_revenue"], list)
    assert isinstance(summary["monthly_orders"], list)
    assert isinstance(summary["daily_orders"], list)
    assert isinstance(summary["monthly_aov"], list)
    assert isinstance(summary["monthly_units_sold"], list)
    assert isinstance(summary["monthly_revenue_growth"], list)
    assert isinstance(summary["customer_data_coverage"], float)
    assert isinstance(summary["customer_revenue_coverage"], float)
    assert isinstance(summary["time_series_coverage"], dict)
    assert set(summary["time_series_coverage"].keys()) == expected_coverage_keys
    assert isinstance(summary["top_selling_products"],list)

def test_generate_sales_summary_missing_price_column():

    df = pd.DataFrame({
        "Invoice": ["INV001", "INV002"],
        "StockCode": ["A01", "B02"],
        "Description": ["Kalem", "Defter"],
        "Quantity": [5, 2]
    })

    with pytest.raises(ValueError, match="Price"):
        generate_sales_summary(df)

@pytest.mark.parametrize(
    "missing_column",
    [
        "Invoice",
        "Customer ID",
        "StockCode",
        "Description",
        "Quantity",
        "Price"
    ]
)
def test_generate_sales_summary_missing_required_columns(
    missing_column
):
    df = pd.DataFrame({
        "Invoice": ["INV001", "INV002"],
        "Customer ID": [101, 102],
        "StockCode": ["A01", "B02"],
        "Description": ["Kalem", "Defter"],
        "Quantity": [5, 2],
        "Price": [10.0, 25.0]
    })

    df = df.drop(columns=[missing_column])

    with pytest.raises(ValueError, match=missing_column):
        generate_sales_summary(df)

def test_calculate_total_units_sold():

    df = pd.DataFrame({
        "Quantity": [5, 3, 7]
    })

    result = calculate_total_units_sold(df)

    assert result == 15
    assert isinstance(result, int)

def test_calculate_total_units_sold_missing_column():

    df = pd.DataFrame({
        "StockCode": ["A01", "B02"],
        "Price": [10.0, 25.0]
    })

    with pytest.raises(ValueError, match="Quantity"):
        calculate_total_units_sold(df)

def test_calculate_total_units_sold_empty_dataframe():

    df = pd.DataFrame(columns=["Quantity"])

    result = calculate_total_units_sold(df)

    assert result == 0
    assert isinstance(result, int)

def test_calculate_total_units_sold_does_not_modify_original():

    df = pd.DataFrame({
        "Quantity": [5, 3, 7]
    })

    original_df = df.copy(deep=True)

    calculate_total_units_sold(df)

    pd.testing.assert_frame_equal(df, original_df)

def test_calculate_average_items_per_order():

    df = pd.DataFrame({
        "Invoice": ["INV001", "INV001", "INV002"],
        "Quantity": [5, 3, 7]
    })

    result = calculate_average_items_per_order(df)

    assert result == 7.5
    assert isinstance(result, float)

def test_calculate_average_items_per_order_empty_dataframe():

    df = pd.DataFrame(columns=[
        "Invoice",
        "Quantity"
    ])

    result = calculate_average_items_per_order(df)

    assert result == 0.0
    assert isinstance(result, float)

@pytest.mark.parametrize(
    "missing_column",
    ["Invoice", "Quantity"]
)
def test_calculate_average_items_per_order_missing_column(
    missing_column
):
    df = pd.DataFrame({
        "Invoice": ["INV001", "INV002"],
        "Quantity": [5, 3]
    })

    df = df.drop(columns=[missing_column])

    with pytest.raises(ValueError, match=missing_column):
        calculate_average_items_per_order(df)

def test_calculate_average_items_per_order_does_not_modify_original():

    df = pd.DataFrame({
        "Invoice": ["INV001", "INV001", "INV002"],
        "Quantity": [5, 3, 7]
    })

    original_df = df.copy(deep=True)

    calculate_average_items_per_order(df)

    pd.testing.assert_frame_equal(df, original_df)

def test_generate_sales_summary_average_items_value():

    df = pd.DataFrame({
        "Invoice": ["INV001", "INV001", "INV002"],
        "Customer ID": [101, 101, 102],
        "StockCode": ["P001", "P002", "P003"],
        "Description": ["Product A", "Product B", "Product C"],
        "Quantity": [5, 3, 7],
        "Price": [10.0, 20.0, 5.0],
        "InvoiceDate": pd.to_datetime(["2009-12-01"] * 3),
    })

    summary = generate_sales_summary(df)

    assert summary["average_items_per_order"] == 7.5

def test_calculate_total_customers():

    df = pd.DataFrame({
        "Customer ID": [101, 102, 101, 103, 102]
    })

    result = calculate_total_customers(df)

    assert result == 3
    assert isinstance(result, int)

def test_calculate_total_customers_with_missing_values():

    df = pd.DataFrame({
        "Customer ID": [101, 102, None, 101, None, 103]
    })

    result = calculate_total_customers(df)

    assert result == 3
    assert isinstance(result, int)

def test_calculate_total_customers_missing_column():

    df = pd.DataFrame({
        "Invoice": ["INV001", "INV002"],
        "Quantity": [5, 3]
    })

    with pytest.raises(ValueError, match="Customer ID"):
        calculate_total_customers(df)

def test_calculate_total_customers_empty_dataframe():

    df = pd.DataFrame(columns=["Customer ID"])

    result = calculate_total_customers(df)

    assert result == 0
    assert isinstance(result, int)

def test_calculate_total_customers_does_not_modify_original():

    df = pd.DataFrame({
        "Customer ID": [101, 102, None, 101, 103]
    })

    original_df = df.copy(deep=True)

    calculate_total_customers(df)

    pd.testing.assert_frame_equal(df, original_df)

def test_calculate_average_orders_per_customer():

    df = pd.DataFrame({
        "Invoice": [
            "INV001",
            "INV001",
            "INV002",
            "INV003",
            "INV004"
        ],
        "Customer ID": [101, 101, 101, 102, 102]
    })

    result = calculate_average_orders_per_customer(df)

    assert result == 2.0
    assert isinstance(result, float)

def test_calculate_average_orders_per_customer_with_missing_values():

    df = pd.DataFrame({
        "Invoice": [
            "INV001",
            "INV002",
            "INV003",
            "INV004",
            "INV005",
            "INV006"
        ],
        "Customer ID": [101, 101, 102, None, 103, None]
    })

    result = calculate_average_orders_per_customer(df)

    assert result == 1.33
    assert isinstance(result, float)

def test_calculate_average_orders_per_customer_all_missing_customers():

    df = pd.DataFrame({
        "Invoice": ["INV001", "INV002", "INV003"],
        "Customer ID": [None, None, None]
    })

    result = calculate_average_orders_per_customer(df)

    assert result == 0.0
    assert isinstance(result, float)

def test_calculate_average_orders_per_customer_empty_dataframe():

    df = pd.DataFrame(columns=[
        "Invoice",
        "Customer ID"
    ])

    result = calculate_average_orders_per_customer(df)

    assert result == 0.0
    assert isinstance(result, float)

@pytest.mark.parametrize("missing_column", [
    "Invoice",
    "Customer ID"
])
def test_calculate_average_orders_per_customer_missing_columns(
    missing_column
):

    df = pd.DataFrame({
        "Invoice": ["INV001", "INV002"],
        "Customer ID": [101, 102]
    })

    df = df.drop(columns=[missing_column])

    with pytest.raises(ValueError, match=missing_column):
        calculate_average_orders_per_customer(df)

def test_calculate_average_orders_per_customer_does_not_modify_original():

    df = pd.DataFrame({
        "Invoice": ["INV001", "INV002", "INV003", "INV004"],
        "Customer ID": [101, None, 102, 101]
    })

    original_df = df.copy(deep=True)

    calculate_average_orders_per_customer(df)

    pd.testing.assert_frame_equal(df, original_df)

def test_generate_sales_summary_average_orders_per_customer_value():

    df = pd.DataFrame({
        "Invoice": ["INV001", "INV002", "INV003", "INV004"],
        "Customer ID": [101, 101, 102, None],
        "StockCode": ["A01", "B02", "C03", "D04"],
        "Description": ["Kalem", "Defter", "Silgi", "Cetvel"],
        "Quantity": [5, 2, 3, 4],
        "Price": [10.0, 25.0, 5.0, 15.0],
        "InvoiceDate": pd.to_datetime(["2009-12-01"] * 4)
    })

    summary = generate_sales_summary(df)

    assert summary["average_orders_per_customer"] == 1.5

def test_calculate_repeat_customers():

    df = pd.DataFrame({
        "Customer ID": [101, 101, 101, 102, 102, 103],
        "Invoice": [
            "INV001",
            "INV001",
            "INV002",
            "INV003",
            "INV004",
            "INV005"
        ]
    })

    result = calculate_repeat_customers(df)

    assert result == 2
    assert isinstance(result, int)

def test_calculate_repeat_customers():

    df = pd.DataFrame({
        "Customer ID": [101, 101, 101, 102, 102, 103],
        "Invoice": [
            "INV001",
            "INV001",
            "INV002",
            "INV003",
            "INV004",
            "INV005"
        ]
    })

    result = calculate_repeat_customers(df)

    assert result == 2
    assert isinstance(result, int)

def test_calculate_repeat_customers_with_missing_ids():

    df = pd.DataFrame({
        "Customer ID": [101, 101, 102, None, None],
        "Invoice": [
            "INV001",
            "INV002",
            "INV003",
            "INV004",
            "INV005"
        ]
    })

    result = calculate_repeat_customers(df)

    assert result == 1
    assert isinstance(result, int)

def test_calculate_repeat_customers_duplicate_invoices():

    df = pd.DataFrame({
        "Customer ID": [101, 101, 101, 102, 102],
        "Invoice": [
            "INV001",
            "INV001",
            "INV001",
            "INV002",
            "INV002"
        ]
    })

    result = calculate_repeat_customers(df)

    assert result == 0
    assert isinstance(result, int)

def test_calculate_repeat_customers_all_missing_ids():

    df = pd.DataFrame({
        "Customer ID": [None, None, None],
        "Invoice": ["INV001", "INV002", "INV003"]
    })

    result = calculate_repeat_customers(df)

    assert result == 0
    assert isinstance(result, int)

def test_calculate_repeat_customers_empty_dataframe():

    df = pd.DataFrame(
        columns=["Customer ID", "Invoice"]
    )

    result = calculate_repeat_customers(df)

    assert result == 0
    assert isinstance(result, int)

@pytest.mark.parametrize(
    "missing_column",
    ["Customer ID", "Invoice"]
)
def test_calculate_repeat_customers_missing_columns(
    missing_column
):

    df = pd.DataFrame({
        "Customer ID": [101, 101, 102],
        "Invoice": ["INV001", "INV002", "INV003"]
    })

    df = df.drop(columns=[missing_column])

    with pytest.raises(ValueError, match=missing_column):
        calculate_repeat_customers(df)

def test_calculate_repeat_customers_does_not_modify_original():

    df = pd.DataFrame({
        "Customer ID": [101, 101, None, 102],
        "Invoice": [
            "INV001",
            "INV002",
            "INV003",
            "INV004"
        ]
    })

    original_df = df.copy(deep=True)

    calculate_repeat_customers(df)

    pd.testing.assert_frame_equal(df, original_df)

def test_generate_sales_summary_repeat_customers_value():

    df = pd.DataFrame({
        "Invoice": [
            "INV001", "INV001", "INV002",
            "INV003", "INV004", "INV005"
        ],
        "Customer ID": [101, 101, 101, 102, 103, None],
        "StockCode": ["P001", "P002", "P003", "P004", "P005", "P006"],
        "Description": [
            "Kalem", "Defter", "Silgi",
            "Cetvel", "Kitap", "Dosya"
        ],
        "Quantity": [5, 3, 2, 4, 6, 1],
        "Price": [10.0, 20.0, 5.0, 15.0, 30.0, 8.0],
        "InvoiceDate": pd.to_datetime(["2009-12-01"] * 6),
    })

    summary = generate_sales_summary(df)

    assert summary["repeat_customers"] == 1

def test_calculate_repeat_customer_rate():

    df = pd.DataFrame({
        "Customer ID": [101, 101, 102, 102, 103, 104],
        "Invoice": [
            "INV001",
            "INV002",
            "INV003",
            "INV004",
            "INV005",
            "INV006"
        ]
    })

    result = calculate_repeat_customer_rate(df)

    assert result == 50.0
    assert isinstance(result, float)

def test_calculate_repeat_customer_rate_rounding():

    df = pd.DataFrame({
        "Customer ID": [101, 101, 102, 103],
        "Invoice": [
            "INV001",
            "INV002",
            "INV003",
            "INV004"
        ]
    })

    result = calculate_repeat_customer_rate(df)

    assert result == 33.33
    assert isinstance(result, float)

def test_calculate_repeat_customer_rate_with_missing_ids():

    df = pd.DataFrame({
        "Customer ID": [101, 101, 102, None, None],
        "Invoice": [
            "INV001",
            "INV002",
            "INV003",
            "INV004",
            "INV005"
        ]
    })

    result = calculate_repeat_customer_rate(df)

    assert result == 50.0
    assert isinstance(result, float)

def test_calculate_repeat_customer_rate_no_repeat_customers():

    df = pd.DataFrame({
        "Customer ID": [101, 101, 102, 103],
        "Invoice": [
            "INV001",
            "INV001",
            "INV002",
            "INV003"
        ]
    })

    result = calculate_repeat_customer_rate(df)

    assert result == 0.0
    assert isinstance(result, float)

def test_calculate_repeat_customer_rate_all_repeat_customers():

    df = pd.DataFrame({
        "Customer ID": [101, 101, 102, 102, 103, 103],
        "Invoice": [
            "INV001",
            "INV002",
            "INV003",
            "INV004",
            "INV005",
            "INV006"
        ]
    })

    result = calculate_repeat_customer_rate(df)

    assert result == 100.0
    assert isinstance(result, float)

def test_calculate_repeat_customer_rate_all_missing_ids():

    df = pd.DataFrame({
        "Customer ID": [None, None, None],
        "Invoice": ["INV001", "INV002", "INV003"]
    })

    result = calculate_repeat_customer_rate(df)

    assert result == 0.0
    assert isinstance(result, float)

def test_calculate_repeat_customer_rate_empty_dataframe():

    df = pd.DataFrame(
        columns=["Customer ID", "Invoice"]
    )

    result = calculate_repeat_customer_rate(df)

    assert result == 0.0
    assert isinstance(result, float)

@pytest.mark.parametrize(
    "missing_column",
    ["Customer ID", "Invoice"]
)
def test_calculate_repeat_customer_rate_missing_columns(
    missing_column
):

    df = pd.DataFrame({
        "Customer ID": [101, 101, 102],
        "Invoice": ["INV001", "INV002", "INV003"]
    })

    df = df.drop(columns=[missing_column])

    with pytest.raises(ValueError, match=missing_column):
        calculate_repeat_customer_rate(df)

def test_calculate_repeat_customer_rate_does_not_modify_original():

    df = pd.DataFrame({
        "Customer ID": [101, 101, None, 102],
        "Invoice": [
            "INV001",
            "INV002",
            "INV003",
            "INV004"
        ]
    })

    original_df = df.copy(deep=True)

    calculate_repeat_customer_rate(df)

    pd.testing.assert_frame_equal(df, original_df)

def test_generate_sales_summary_repeat_customer_rate_value():

    df = pd.DataFrame({
        "Invoice": [
            "INV001",
            "INV001",
            "INV002",
            "INV003",
            "INV004",
            "INV005"
        ],
        "Customer ID": [101, 101, 101, 102, 103, None],
        "StockCode": [
            "P001", "P002", "P003",
            "P004", "P005", "P006"
        ],
        "Description": [
            "Kalem", "Defter", "Silgi",
            "Cetvel", "Kitap", "Dosya"
        ],
        "Quantity": [5, 3, 2, 4, 6, 1],
        "Price": [10.0, 20.0, 5.0, 15.0, 30.0, 8.0],
        "InvoiceDate": pd.to_datetime(["2009-12-01"] * 6)
    })

    summary = generate_sales_summary(df)

    assert summary["repeat_customer_rate"] == 33.33

def test_calculate_average_revenue_per_customer():

    df = pd.DataFrame({
        "Customer ID": [101, 101, 102, 103],
        "Quantity": [2, 3, 4, 5],
        "Price": [100.0, 50.0, 50.0, 70.0]
    })

    result = calculate_average_revenue_per_customer(df)

    assert result == 300.0
    assert isinstance(result, float)

def test_calculate_average_revenue_per_customer_rounding():

    df = pd.DataFrame({
        "Customer ID": [101, 102, 103],
        "Quantity": [1, 1, 1],
        "Price": [100.0, 100.0, 100.0]
    })

    df.loc[2, "Price"] = 101.0

    result = calculate_average_revenue_per_customer(df)

    assert result == 100.33
    assert isinstance(result, float)

def test_calculate_average_revenue_per_customer_with_missing_ids():

    df = pd.DataFrame({
        "Customer ID": [101, 101, 102, None, None],
        "Quantity": [2, 3, 4, 5, 2],
        "Price": [100.0, 50.0, 50.0, 70.0, 100.0]
    })

    result = calculate_average_revenue_per_customer(df)

    assert result == 275.0
    assert isinstance(result, float)

def test_calculate_average_revenue_per_customer_all_missing_ids():

    df = pd.DataFrame({
        "Customer ID": [None, None, None],
        "Quantity": [2, 3, 4],
        "Price": [100.0, 50.0, 50.0]
    })

    result = calculate_average_revenue_per_customer(df)

    assert result == 0.0
    assert isinstance(result, float)

def test_calculate_average_revenue_per_customer_empty_dataframe():

    df = pd.DataFrame(
        columns=["Customer ID", "Quantity", "Price"]
    )

    result = calculate_average_revenue_per_customer(df)

    assert result == 0.0
    assert isinstance(result, float)

@pytest.mark.parametrize(
    "missing_column",
    ["Customer ID", "Quantity", "Price"]
)
def test_calculate_average_revenue_per_customer_missing_columns(
    missing_column
):

    df = pd.DataFrame({
        "Customer ID": [101, 101, 102],
        "Quantity": [2, 3, 4],
        "Price": [100.0, 50.0, 50.0]
    })

    df = df.drop(columns=[missing_column])

    with pytest.raises(ValueError, match=missing_column):
        calculate_average_revenue_per_customer(df)

def test_calculate_average_revenue_per_customer_does_not_modify_original():

    df = pd.DataFrame({
        "Customer ID": [101, 101, None, 102],
        "Quantity": [2, 3, 5, 4],
        "Price": [100.0, 50.0, 70.0, 50.0]
    })

    original_df = df.copy(deep=True)

    calculate_average_revenue_per_customer(df)

    pd.testing.assert_frame_equal(df, original_df)

def test_generate_sales_summary_average_revenue_per_customer_value():

    df = pd.DataFrame({
        "Invoice": ["INV001", "INV001", "INV002", "INV003"],
        "Customer ID": [101, 101, 102, None],
        "StockCode": ["P001", "P002", "P003", "P004"],
        "Description": ["Kalem", "Defter", "Silgi", "Cetvel"],
        "Quantity": [2, 3, 4, 5],
        "Price": [100.0, 50.0, 50.0, 70.0],
        "InvoiceDate": pd.to_datetime(["2009-12-01"] * 4)
    })

    summary = generate_sales_summary(df)

    assert summary["average_revenue_per_customer"] == 275.0

def test_get_top_revenue_customers():

    df = pd.DataFrame({
        "Customer ID": [101, 102, 101, 103],
        "Quantity": [2, 5, 3, 4],
        "Price": [100.0, 100.0, 50.0, 50.0]
    })

    result = get_top_revenue_customers(df)

    assert isinstance(result, pd.DataFrame)
    assert len(result) == 3
    assert list(result.columns) == ["Customer ID", "Revenue"]

    assert result["Customer ID"].tolist() == [102, 101, 103]
    assert result["Revenue"].tolist() == [500.0, 350.0, 200.0]

def test_get_top_revenue_customers_sorted_descending():

    df = pd.DataFrame({
        "Customer ID": [103, 101, 104, 102, 101],
        "Quantity": [1, 2, 3, 4, 5],
        "Price": [50.0, 100.0, 100.0, 100.0, 100.0]
    })

    result = get_top_revenue_customers(df)

    assert result["Revenue"].is_monotonic_decreasing

    assert result["Customer ID"].tolist() == [
        101, 102, 104, 103
    ]

def test_get_top_revenue_customers_top_n():

    df = pd.DataFrame({
        "Customer ID": [101, 102, 103, 104, 105],
        "Quantity": [2, 5, 3, 4, 1],
        "Price": [100.0, 100.0, 100.0, 100.0, 100.0]
    })

    result = get_top_revenue_customers(df, top_n=3)

    assert len(result) == 3
    assert result["Customer ID"].tolist() == [102, 104, 103]
    assert result["Revenue"].tolist() == [500.0, 400.0, 300.0]

@pytest.mark.parametrize("invalid_top_n", [0, -1, -5])
def test_get_top_revenue_customers_invalid_top_n(
    invalid_top_n
):

    df = pd.DataFrame({
        "Customer ID": [101, 102, 103],
        "Quantity": [2, 5, 3],
        "Price": [100.0, 100.0, 50.0]
    })

    with pytest.raises(
        ValueError,
        match="top_n must be greater than 0"
    ):
        get_top_revenue_customers(
            df,
            top_n=invalid_top_n
        )

def test_get_top_revenue_customers_with_missing_ids():

    df = pd.DataFrame({
        "Customer ID": [101, None, 102, 101, None, 103],
        "Quantity": [2, 10, 5, 3, 8, 4],
        "Price": [100.0, 100.0, 100.0, 50.0, 100.0, 50.0]
    })

    result = get_top_revenue_customers(df)

    assert len(result) == 3
    assert result["Customer ID"].notna().all()

    assert result["Customer ID"].tolist() == [102, 101, 103]
    assert result["Revenue"].tolist() == [500.0, 350.0, 200.0]

def test_get_top_revenue_customers_empty_dataframe():

    df = pd.DataFrame(
        columns=["Customer ID", "Quantity", "Price"]
    )

    result = get_top_revenue_customers(df)

    assert isinstance(result, pd.DataFrame)
    assert result.empty
    assert list(result.columns) == ["Customer ID", "Revenue"]

@pytest.mark.parametrize(
    "missing_column",
    ["Customer ID", "Quantity", "Price"]
)
def test_get_top_revenue_customers_missing_columns(
    missing_column
):

    df = pd.DataFrame({
        "Customer ID": [101, 102, 103],
        "Quantity": [2, 5, 3],
        "Price": [100.0, 100.0, 50.0]
    })

    df = df.drop(columns=[missing_column])

    with pytest.raises(ValueError, match=missing_column):
        get_top_revenue_customers(df)

def test_get_top_revenue_customers_does_not_modify_original():

    df = pd.DataFrame({
        "Customer ID": [101, 102, None, 101],
        "Quantity": [2, 5, 4, 3],
        "Price": [100.0, 100.0, 70.0, 50.0]
    })

    original_df = df.copy(deep=True)

    get_top_revenue_customers(df)

    pd.testing.assert_frame_equal(df, original_df)

def test_generate_sales_summary_top_revenue_customers_value():

    df = pd.DataFrame({
        "Invoice": ["INV001", "INV001", "INV002", "INV003"],
        "Customer ID": [101, 101, 102, None],
        "StockCode": ["P001", "P002", "P003", "P004"],
        "Description": ["Kalem", "Defter", "Silgi", "Cetvel"],
        "Quantity": [2, 3, 4, 5],
        "Price": [100.0, 50.0, 100.0, 200.0],
        "InvoiceDate": pd.to_datetime(["2009-12-01"] * 4)
    })

    summary = generate_sales_summary(df)

    assert summary["top_revenue_customers"] == [
        {"Customer ID": 102, "Revenue": 400.0},
        {"Customer ID": 101, "Revenue": 350.0}
    ]

def test_calculate_top_customer_revenue_share():

    df = pd.DataFrame({
        "Customer ID": [101, 102, 103, 104],
        "Quantity": [5, 3, 1, 1],
        "Price": [100.0, 100.0, 100.0, 100.0]
    })

    result = calculate_top_customer_revenue_share(
        df,
        top_n=2
    )

    assert result == 80.0
    assert isinstance(result, float)

def test_calculate_top_customer_revenue_share_rounding():

    df = pd.DataFrame({
        "Customer ID": [101, 102, 103],
        "Quantity": [1, 1, 1],
        "Price": [100.0, 100.0, 100.0]
    })

    result = calculate_top_customer_revenue_share(
        df,
        top_n=1
    )

    assert result == 33.33
    assert isinstance(result, float)

@pytest.mark.parametrize(
    "top_n, expected_share",
    [
        (1, 40.0),
        (2, 70.0),
        (3, 90.0),
        (4, 100.0),
        (10, 100.0)
    ]
)
def test_calculate_top_customer_revenue_share_top_n(
    top_n, expected_share
):

    df = pd.DataFrame({
        "Customer ID": [101, 102, 103, 104],
        "Quantity": [4, 3, 2, 1],
        "Price": [100.0, 100.0, 100.0, 100.0]
    })

    result = calculate_top_customer_revenue_share(
        df,
        top_n=top_n
    )

    assert result == expected_share
    assert isinstance(result, float)

@pytest.mark.parametrize("invalid_top_n", [0, -1, -5])
def test_calculate_top_customer_revenue_share_invalid_top_n(
    invalid_top_n
):

    df = pd.DataFrame({
        "Customer ID": [101, 102, 103],
        "Quantity": [4, 3, 2],
        "Price": [100.0, 100.0, 100.0]
    })

    with pytest.raises(
        ValueError,
        match="top_n must be greater than 0"
    ):
        calculate_top_customer_revenue_share(
            df,
            top_n=invalid_top_n
        )

def test_calculate_top_customer_revenue_share_with_missing_ids():

    df = pd.DataFrame({
        "Customer ID": [101, 102, 103, None],
        "Quantity": [4, 3, 1, 2],
        "Price": [100.0, 100.0, 100.0, 100.0]
    })

    result = calculate_top_customer_revenue_share(
        df,
        top_n=2
    )

    assert result == 70.0
    assert isinstance(result, float)

def test_calculate_top_customer_revenue_share_all_missing_ids():

    df = pd.DataFrame({
        "Customer ID": [None, None, None],
        "Quantity": [4, 3, 2],
        "Price": [100.0, 100.0, 100.0]
    })

    result = calculate_top_customer_revenue_share(df)

    assert result == 0.0
    assert isinstance(result, float)

def test_calculate_top_customer_revenue_share_zero_revenue():

    df = pd.DataFrame({
        "Customer ID": [101, 102, 103],
        "Quantity": [2, 3, 4],
        "Price": [0.0, 0.0, 0.0]
    })

    result = calculate_top_customer_revenue_share(df)

    assert result == 0.0
    assert isinstance(result, float)

def test_calculate_top_customer_revenue_share_empty_dataframe():

    df = pd.DataFrame(
        columns=["Customer ID", "Quantity", "Price"]
    )

    result = calculate_top_customer_revenue_share(df)

    assert result == 0.0
    assert isinstance(result, float)

@pytest.mark.parametrize(
    "missing_column",
    ["Customer ID", "Quantity", "Price"]
)
def test_calculate_top_customer_revenue_share_missing_columns(
    missing_column
):

    df = pd.DataFrame({
        "Customer ID": [101, 102, 103],
        "Quantity": [4, 3, 2],
        "Price": [100.0, 100.0, 100.0]
    })

    df = df.drop(columns=[missing_column])

    with pytest.raises(
        ValueError,
        match=missing_column
    ):
        calculate_top_customer_revenue_share(df)

def test_calculate_top_customer_revenue_share_does_not_modify_original():

    df = pd.DataFrame({
        "Customer ID": [101, 102, None, 101],
        "Quantity": [4, 3, 2, 1],
        "Price": [100.0, 100.0, 70.0, 50.0]
    })

    original_df = df.copy(deep=True)

    calculate_top_customer_revenue_share(
        df,
        top_n=2
    )

    pd.testing.assert_frame_equal(df, original_df)

def test_generate_sales_summary_top_customer_revenue_share_value():

    df = pd.DataFrame({
        "Invoice": ["INV001", "INV001", "INV002", "INV003"],
        "Customer ID": [101, 101, 102, None],
        "StockCode": ["P001", "P002", "P003", "P004"],
        "Description": ["Kalem", "Defter", "Silgi", "Cetvel"],
        "Quantity": [2, 3, 4, 5],
        "Price": [100.0, 50.0, 100.0, 50.0],
        "InvoiceDate": pd.to_datetime(["2009-12-01"] * 4)
    })

    summary = generate_sales_summary(df)

    assert summary["top_customer_revenue_share"] == 75.0

def test_calculate_average_units_per_customer():

    df = pd.DataFrame({
        "Customer ID": [101, 101, 102, 103],
        "Quantity": [10, 20, 15, 15]
    })

    result = calculate_average_units_per_customer(df)

    assert result == 20.0
    assert isinstance(result, float)

def test_calculate_average_units_per_customer_rounding():

    df = pd.DataFrame({
        "Customer ID": [101, 102, 103],
        "Quantity": [10, 10, 11]
    })

    result = calculate_average_units_per_customer(df)

    assert result == 10.33
    assert isinstance(result, float)

def test_calculate_average_units_per_customer_with_missing_ids():

    df = pd.DataFrame({
        "Customer ID": [101, 101, 102, None, None],
        "Quantity": [10, 20, 30, 15, 25]
    })

    result = calculate_average_units_per_customer(df)

    assert result == 30.0
    assert isinstance(result, float)

def test_calculate_average_units_per_customer_all_missing_ids():

    df = pd.DataFrame({
        "Customer ID": [None, None, None],
        "Quantity": [10, 20, 30]
    })

    result = calculate_average_units_per_customer(df)

    assert result == 0.0
    assert isinstance(result, float)

def test_calculate_average_units_per_customer_empty_dataframe():

    df = pd.DataFrame(
        columns=["Customer ID", "Quantity"]
    )

    result = calculate_average_units_per_customer(df)

    assert result == 0.0
    assert isinstance(result, float)

@pytest.mark.parametrize(
    "missing_column",
    ["Customer ID", "Quantity"]
)
def test_calculate_average_units_per_customer_missing_columns(
    missing_column
):

    df = pd.DataFrame({
        "Customer ID": [101, 102, 103],
        "Quantity": [10, 20, 30]
    })

    df = df.drop(columns=[missing_column])

    with pytest.raises(
        ValueError,
        match=missing_column
    ):
        calculate_average_units_per_customer(df)

def test_calculate_average_units_per_customer_does_not_modify_original():

    df = pd.DataFrame({
        "Customer ID": [101, 101, None, 102],
        "Quantity": [10, 20, 30, 40]
    })

    original_df = df.copy(deep=True)

    calculate_average_units_per_customer(df)

    pd.testing.assert_frame_equal(df, original_df)

def test_generate_sales_summary_average_units_per_customer_value():

    df = pd.DataFrame({
        "Invoice": ["INV001", "INV001", "INV002", "INV003"],
        "Customer ID": [101, 101, 102, None],
        "StockCode": ["P001", "P002", "P003", "P004"],
        "Description": ["Kalem", "Defter", "Silgi", "Cetvel"],
        "Quantity": [10, 20, 30, 40],
        "Price": [10.0, 20.0, 5.0, 15.0],
        "InvoiceDate": pd.to_datetime(["2009-12-01"] * 4)
    })

    summary = generate_sales_summary(df)

    assert summary["average_units_per_customer"] == 30.0

def test_calculate_single_purchase_customers():

    df = pd.DataFrame({
        "Customer ID": [101, 101, 102, 103, 104, 104],
        "Invoice": [
            "INV001",
            "INV002",
            "INV003",
            "INV004",
            "INV005",
            "INV005"
        ]
    })

    result = calculate_single_purchase_customers(df)

    assert result == 3
    assert isinstance(result, int)

def test_calculate_single_purchase_customers_with_missing_ids():

    df = pd.DataFrame({
        "Customer ID": [101, 101, 102, 103, None, None],
        "Invoice": [
            "INV001",
            "INV002",
            "INV003",
            "INV004",
            "INV005",
            "INV006"
        ]
    })

    result = calculate_single_purchase_customers(df)

    assert result == 2
    assert isinstance(result, int)

def test_calculate_single_purchase_customers_duplicate_invoices():

    df = pd.DataFrame({
        "Customer ID": [101, 101, 101, 102, 102],
        "Invoice": [
            "INV001",
            "INV001",
            "INV001",
            "INV002",
            "INV002"
        ]
    })

    result = calculate_single_purchase_customers(df)

    assert result == 2
    assert isinstance(result, int)

def test_calculate_single_purchase_customers_all_repeat_customers():

    df = pd.DataFrame({
        "Customer ID": [101, 101, 102, 102, 103, 103],
        "Invoice": [
            "INV001",
            "INV002",
            "INV003",
            "INV004",
            "INV005",
            "INV006"
        ]
    })

    result = calculate_single_purchase_customers(df)

    assert result == 0
    assert isinstance(result, int)

def test_calculate_single_purchase_customers_all_single_purchase():

    df = pd.DataFrame({
        "Customer ID": [101, 102, 103, 104],
        "Invoice": [
            "INV001",
            "INV002",
            "INV003",
            "INV004"
        ]
    })

    result = calculate_single_purchase_customers(df)

    assert result == 4
    assert isinstance(result, int)

def test_calculate_single_purchase_customers_all_missing_ids():

    df = pd.DataFrame({
        "Customer ID": [None, None, None],
        "Invoice": ["INV001", "INV002", "INV003"]
    })

    result = calculate_single_purchase_customers(df)

    assert result == 0
    assert isinstance(result, int)

def test_calculate_single_purchase_customers_empty_dataframe():

    df = pd.DataFrame(
        columns=["Customer ID", "Invoice"]
    )

    result = calculate_single_purchase_customers(df)

    assert result == 0
    assert isinstance(result, int)

@pytest.mark.parametrize(
    "missing_column",
    ["Customer ID", "Invoice"]
)
def test_calculate_single_purchase_customers_missing_columns(
    missing_column
):

    df = pd.DataFrame({
        "Customer ID": [101, 101, 102],
        "Invoice": ["INV001", "INV002", "INV003"]
    })

    df = df.drop(columns=[missing_column])

    with pytest.raises(ValueError, match=missing_column):
        calculate_single_purchase_customers(df)

def test_calculate_single_purchase_customers_does_not_modify_original():

    df = pd.DataFrame({
        "Customer ID": [101, 101, None, 102],
        "Invoice": [
            "INV001",
            "INV002",
            "INV003",
            "INV004"
        ]
    })

    original_df = df.copy(deep=True)

    calculate_single_purchase_customers(df)

    pd.testing.assert_frame_equal(df, original_df)

def test_generate_sales_summary_single_purchase_customers_value():

    df = pd.DataFrame({
        "Invoice": [
            "INV001", "INV001", "INV002",
            "INV003", "INV004", "INV005"
        ],
        "Customer ID": [101, 101, 101, 102, 103, None],
        "StockCode": [
            "P001", "P002", "P003",
            "P004", "P005", "P006"
        ],
        "Description": [
            "Kalem", "Defter", "Silgi",
            "Cetvel", "Kitap", "Dosya"
        ],
        "Quantity": [5, 3, 2, 4, 6, 1],
        "Price": [10.0, 20.0, 5.0, 15.0, 30.0, 8.0],
        "InvoiceDate": pd.to_datetime(["2009-12-01"] * 6)
    })

    summary = generate_sales_summary(df)

    assert summary["single_purchase_customers"] == 2

def test_calculate_single_purchase_customer_rate():

    df = pd.DataFrame({
        "Customer ID": [101, 101, 102, 103, 104],
        "Invoice": [
            "INV001",
            "INV002",
            "INV003",
            "INV004",
            "INV005"
        ]
    })

    result = calculate_single_purchase_customer_rate(df)

    assert result == 75.0
    assert isinstance(result, float)

def test_calculate_single_purchase_customer_rate_rounding():

    df = pd.DataFrame({
        "Customer ID": [101, 101, 102, 103],
        "Invoice": [
            "INV001",
            "INV002",
            "INV003",
            "INV004"
        ]
    })

    result = calculate_single_purchase_customer_rate(df)

    assert result == 66.67
    assert isinstance(result, float)

def test_calculate_single_purchase_customer_rate_with_missing_ids():

    df = pd.DataFrame({
        "Customer ID": [101, 101, 102, 103, None, None],
        "Invoice": [
            "INV001",
            "INV002",
            "INV003",
            "INV004",
            "INV005",
            "INV006"
        ]
    })

    result = calculate_single_purchase_customer_rate(df)

    assert result == 66.67
    assert isinstance(result, float)

def test_calculate_single_purchase_customer_rate_zero():

    df = pd.DataFrame({
        "Customer ID": [101, 101, 102, 102, 103, 103],
        "Invoice": [
            "INV001",
            "INV002",
            "INV003",
            "INV004",
            "INV005",
            "INV006"
        ]
    })

    result = calculate_single_purchase_customer_rate(df)

    assert result == 0.0
    assert isinstance(result, float)

def test_calculate_single_purchase_customer_rate_all_single_purchase():

    df = pd.DataFrame({
        "Customer ID": [101, 101, 102, 103, 104],
        "Invoice": [
            "INV001",
            "INV001",
            "INV002",
            "INV003",
            "INV004"
        ]
    })

    result = calculate_single_purchase_customer_rate(df)

    assert result == 100.0
    assert isinstance(result, float)

def test_calculate_single_purchase_customer_rate_all_missing_ids():

    df = pd.DataFrame({
        "Customer ID": [None, None, None],
        "Invoice": ["INV001", "INV002", "INV003"]
    })

    result = calculate_single_purchase_customer_rate(df)

    assert result == 0.0
    assert isinstance(result, float)

def test_calculate_single_purchase_customer_rate_empty_dataframe():

    df = pd.DataFrame(
        columns=["Customer ID", "Invoice"]
    )

    result = calculate_single_purchase_customer_rate(df)

    assert result == 0.0
    assert isinstance(result, float)

@pytest.mark.parametrize(
    "missing_column",
    ["Customer ID", "Invoice"]
)
def test_calculate_single_purchase_customer_rate_missing_columns(
    missing_column
):

    df = pd.DataFrame({
        "Customer ID": [101, 101, 102],
        "Invoice": ["INV001", "INV002", "INV003"]
    })

    df = df.drop(columns=[missing_column])

    with pytest.raises(ValueError, match=missing_column):
        calculate_single_purchase_customer_rate(df)

def test_calculate_single_purchase_customer_rate_does_not_modify_original():

    df = pd.DataFrame({
        "Customer ID": [101, 101, None, 102],
        "Invoice": [
            "INV001",
            "INV002",
            "INV003",
            "INV004"
        ]
    })

    original_df = df.copy(deep=True)

    calculate_single_purchase_customer_rate(df)

    pd.testing.assert_frame_equal(df, original_df)

def test_generate_sales_summary_single_purchase_customer_rate_value():

    df = pd.DataFrame({
        "Invoice": [
            "INV001", "INV001", "INV002",
            "INV003", "INV004", "INV005"
        ],
        "Customer ID": [101, 101, 101, 102, 103, None],
        "StockCode": [
            "P001", "P002", "P003",
            "P004", "P005", "P006"
        ],
        "Description": [
            "Kalem", "Defter", "Silgi",
            "Cetvel", "Kitap", "Dosya"
        ],
        "Quantity": [5, 3, 2, 4, 6, 1],
        "Price": [10.0, 20.0, 5.0, 15.0, 30.0, 8.0],
        "InvoiceDate": pd.to_datetime(["2009-12-01"] * 6)
    })

    summary = generate_sales_summary(df)

    assert summary["single_purchase_customer_rate"] == 66.67

def test_customer_metrics_consistency():

    df = pd.DataFrame({
        "Customer ID": [101, 101, 102, 103, None],
        "Invoice": [
            "INV001",
            "INV002",
            "INV003",
            "INV004",
            "INV005"
        ]
    })

    total_customers = calculate_total_customers(df)

    repeat_customers = calculate_repeat_customers(df)

    single_purchase_customers = (
        calculate_single_purchase_customers(df)
    )

    repeat_rate = calculate_repeat_customer_rate(df)

    single_purchase_rate = (
        calculate_single_purchase_customer_rate(df)
    )

    assert (
        repeat_customers + single_purchase_customers
        == total_customers
    )

    assert (
        repeat_rate + single_purchase_rate
        == pytest.approx(100.0)
    )

def test_customer_metrics_consistency_empty_dataframe():

    df = pd.DataFrame(
        columns=["Customer ID", "Invoice"]
    )

    total_customers = calculate_total_customers(df)

    repeat_customers = calculate_repeat_customers(df)

    single_purchase_customers = (
        calculate_single_purchase_customers(df)
    )

    repeat_rate = calculate_repeat_customer_rate(df)

    single_purchase_rate = (
        calculate_single_purchase_customer_rate(df)
    )

    assert total_customers == 0
    assert repeat_customers == 0
    assert single_purchase_customers == 0

    assert repeat_rate == 0.0
    assert single_purchase_rate == 0.0

def test_generate_sales_summary_customer_metrics_consistency():

    df = pd.DataFrame({
        "Invoice": [
            "INV001", "INV001", "INV002",
            "INV003", "INV004", "INV005"
        ],
        "Customer ID": [101, 101, 101, 102, 103, None],
        "StockCode": [
            "P001", "P002", "P003",
            "P004", "P005", "P006"
        ],
        "Description": [
            "Kalem", "Defter", "Silgi",
            "Cetvel", "Kitap", "Dosya"
        ],
        "Quantity": [5, 3, 2, 4, 6, 1],
        "Price": [10.0, 20.0, 5.0, 15.0, 30.0, 8.0],
        "InvoiceDate": pd.to_datetime(["2009-12-01"] * 6)
    })

    summary = generate_sales_summary(df)

    assert (
        summary["repeat_customers"]
        + summary["single_purchase_customers"]
        == summary["total_customers"]
    )

    assert (
        summary["repeat_customer_rate"]
        + summary["single_purchase_customer_rate"]
        == pytest.approx(100.0, abs=0.01)
    )

def test_generate_sales_summary_empty_customer_metrics():

    df = pd.DataFrame(
        columns=[
            "Invoice",
            "Customer ID",
            "StockCode",
            "Description",
            "Quantity",
            "Price",
            "InvoiceDate"
        ]
    )

    summary = generate_sales_summary(df)

    assert summary["total_customers"] == 0
    assert summary["repeat_customers"] == 0
    assert summary["single_purchase_customers"] == 0

    assert summary["repeat_customer_rate"] == 0.0
    assert summary["single_purchase_customer_rate"] == 0.0

def test_calculate_daily_revenue():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2009-12-01 09:30:00",
            "2009-12-01 14:45:00",
            "2009-12-02 11:20:00",
            "2009-12-03 10:15:00",
            "2009-12-03 15:30:00"
        ]),
        "Quantity": [5, 3, 4, 6, 4],
        "Price": [20.0, 50.0, 100.0, 50.0, 100.0]
    })

    result = calculate_daily_revenue(df)

    expected = pd.DataFrame({
        "Date": pd.to_datetime([
            "2009-12-01",
            "2009-12-02",
            "2009-12-03"
        ]),
        "Revenue": [250.0, 400.0, 700.0]
    })

    pd.testing.assert_frame_equal(result, expected)

def test_calculate_daily_revenue_sorted_dates():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2009-12-03 10:00:00",
            "2009-12-01 09:30:00",
            "2009-12-02 14:00:00",
            "2009-12-01 16:30:00"
        ]),
        "Quantity": [4, 2, 3, 5],
        "Price": [100.0, 50.0, 100.0, 20.0]
    })

    result = calculate_daily_revenue(df)

    expected = pd.DataFrame({
        "Date": pd.to_datetime([
            "2009-12-01",
            "2009-12-02",
            "2009-12-03"
        ]),
        "Revenue": [200.0, 300.0, 400.0]
    })

    pd.testing.assert_frame_equal(result, expected)

    assert result["Date"].is_monotonic_increasing

def test_calculate_daily_revenue_rounding():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2009-12-01 09:30:00",
            "2009-12-01 14:45:00",
            "2009-12-02 11:20:00"
        ]),
        "Quantity": [3, 2, 3],
        "Price": [10.333, 5.678, 7.777]
    })

    result = calculate_daily_revenue(df)

    expected = pd.DataFrame({
        "Date": pd.to_datetime([
            "2009-12-01",
            "2009-12-02"
        ]),
        "Revenue": [42.36, 23.33]
    })

    pd.testing.assert_frame_equal(result, expected)

def test_calculate_daily_revenue_missing_dates():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2009-12-01 09:30:00",
            None,
            "2009-12-01 14:45:00",
            "2009-12-02 11:20:00",
            None
        ]),
        "Quantity": [2, 5, 3, 4, 6],
        "Price": [100.0, 50.0, 50.0, 100.0, 20.0]
    })

    result = calculate_daily_revenue(df)

    expected = pd.DataFrame({
        "Date": pd.to_datetime([
            "2009-12-01",
            "2009-12-02"
        ]),
        "Revenue": [350.0, 400.0]
    })

    pd.testing.assert_frame_equal(result, expected)

    assert result["Date"].isna().sum() == 0

def test_calculate_daily_revenue_invalid_dates():

    df = pd.DataFrame({
        "InvoiceDate": [
            "2009-12-01 09:30:00",
            "invalid_date",
            "2009-12-02 11:20:00"
        ],
        "Quantity": [2, 3, 4],
        "Price": [100.0, 50.0, 100.0]
    })

    with pytest.raises(ValueError):
        calculate_daily_revenue(df)

def test_calculate_daily_revenue_empty_dataframe():

    df = pd.DataFrame(
        columns=[
            "InvoiceDate",
            "Quantity",
            "Price"
        ]
    )

    result = calculate_daily_revenue(df)

    assert result.empty

    assert list(result.columns) == [
        "Date",
        "Revenue"
    ]

    assert isinstance(result, pd.DataFrame)

@pytest.mark.parametrize(
    "missing_column",
    ["InvoiceDate", "Quantity", "Price"]
)
def test_calculate_daily_revenue_missing_required_columns(
    missing_column
):

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2009-12-01 09:30:00",
            "2009-12-02 11:20:00"
        ]),
        "Quantity": [2, 4],
        "Price": [100.0, 50.0]
    })

    df = df.drop(columns=[missing_column])

    with pytest.raises(
        ValueError,
        match=f"Missing required column: {missing_column}"
    ):
        calculate_daily_revenue(df)

def test_calculate_daily_revenue_does_not_modify_original():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2009-12-02 09:30:00",
            "2009-12-01 14:45:00",
            "2009-12-01 11:20:00"
        ]),
        "Quantity": [2, 3, 4],
        "Price": [100.0, 50.0, 100.0]
    })

    original_df = df.copy(deep=True)

    calculate_daily_revenue(df)

    pd.testing.assert_frame_equal(df, original_df)

def test_calculate_daily_revenue_total_consistency():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2009-12-01 09:30:00",
            "2009-12-01 14:45:00",
            "2009-12-02 11:20:00",
            "2009-12-03 10:15:00"
        ]),
        "Quantity": [2, 3, 4, 5],
        "Price": [100.0, 50.0, 100.0, 60.0]
    })

    daily_revenue = calculate_daily_revenue(df)

    total_revenue = calculate_total_revenue(df)

    assert daily_revenue["Revenue"].sum() == pytest.approx(
        total_revenue
    )

def test_generate_sales_summary_daily_revenue_value():

    df = pd.DataFrame({
        "Invoice": ["INV001", "INV001", "INV002", "INV003"],
        "Customer ID": [101, 101, 102, 103],
        "StockCode": ["P001", "P002", "P003", "P004"],
        "Description": ["Kalem", "Defter", "Silgi", "Cetvel"],
        "Quantity": [2, 3, 4, 5],
        "Price": [100.0, 50.0, 100.0, 60.0],
        "InvoiceDate": pd.to_datetime([
            "2009-12-01 09:30:00",
            "2009-12-01 09:30:00",
            "2009-12-02 11:20:00",
            "2009-12-03 10:15:00"
        ])
    })

    summary = generate_sales_summary(df)

    expected = [
        {"Date": "2009-12-01", "Revenue": 350.0},
        {"Date": "2009-12-02", "Revenue": 400.0},
        {"Date": "2009-12-03", "Revenue": 300.0}
    ]

    assert summary["daily_revenue"] == expected

def test_generate_sales_summary_daily_revenue_json_serializable():

    df = pd.DataFrame({
        "Invoice": ["INV001", "INV002"],
        "Customer ID": [101, 102],
        "StockCode": ["P001", "P002"],
        "Description": ["Kalem", "Defter"],
        "Quantity": [2, 4],
        "Price": [100.0, 50.0],
        "InvoiceDate": pd.to_datetime([
            "2009-12-01 09:30:00",
            "2009-12-02 11:20:00"
        ])
    })

    summary = generate_sales_summary(df)

    json_output = json.dumps(summary)

    restored_summary = json.loads(json_output)

    assert restored_summary["daily_revenue"] == [
        {"Date": "2009-12-01", "Revenue": 200.0},
        {"Date": "2009-12-02", "Revenue": 200.0}
    ]

def test_calculate_monthly_revenue():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2009-12-01 09:30:00",
            "2009-12-15 14:45:00",
            "2009-12-28 11:20:00",
            "2010-01-03 10:15:00",
            "2010-01-20 15:30:00"
        ]),
        "Quantity": [2, 3, 4, 5, 6],
        "Price": [100.0, 50.0, 100.0, 60.0, 100.0]
    })

    result = calculate_monthly_revenue(df)

    expected = pd.DataFrame({
        "Month": pd.PeriodIndex(
            ["2009-12", "2010-01"],
            freq="M"
        ),
        "Revenue": [750.0, 900.0]
    })

    pd.testing.assert_frame_equal(result, expected)

def test_calculate_monthly_revenue_sorted_months():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2010-02-10 09:30:00",
            "2009-12-15 14:45:00",
            "2010-01-20 11:20:00",
            "2009-12-28 10:15:00"
        ]),
        "Quantity": [4, 2, 3, 5],
        "Price": [100.0, 50.0, 100.0, 20.0]
    })

    result = calculate_monthly_revenue(df)

    expected = pd.DataFrame({
        "Month": pd.PeriodIndex(
            ["2009-12", "2010-01", "2010-02"],
            freq="M"
        ),
        "Revenue": [200.0, 300.0, 400.0]
    })

    pd.testing.assert_frame_equal(result, expected)

    assert result["Month"].is_monotonic_increasing

def test_calculate_monthly_revenue_rounding():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2009-12-01 09:30:00",
            "2009-12-15 14:45:00",
            "2010-01-20 11:20:00"
        ]),
        "Quantity": [3, 2, 3],
        "Price": [10.333, 5.678, 7.777]
    })

    result = calculate_monthly_revenue(df)

    expected = pd.DataFrame({
        "Month": pd.PeriodIndex(
            ["2009-12", "2010-01"],
            freq="M"
        ),
        "Revenue": [42.36, 23.33]
    })

    pd.testing.assert_frame_equal(result, expected)

def test_calculate_monthly_revenue_different_years():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2009-12-01 09:30:00",
            "2009-12-15 14:45:00",
            "2010-12-03 11:20:00",
            "2010-12-20 10:15:00"
        ]),
        "Quantity": [2, 3, 4, 5],
        "Price": [100.0, 50.0, 100.0, 60.0]
    })

    result = calculate_monthly_revenue(df)

    expected = pd.DataFrame({
        "Month": pd.PeriodIndex(
            ["2009-12", "2010-12"],
            freq="M"
        ),
        "Revenue": [350.0, 700.0]
    })

    pd.testing.assert_frame_equal(result, expected)

def test_calculate_monthly_revenue_missing_dates():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2009-12-01 09:30:00",
            None,
            "2009-12-15 14:45:00",
            "2010-01-20 11:20:00",
            None
        ]),
        "Quantity": [2, 5, 3, 4, 6],
        "Price": [100.0, 50.0, 50.0, 100.0, 20.0]
    })

    result = calculate_monthly_revenue(df)

    expected = pd.DataFrame({
        "Month": pd.PeriodIndex(
            ["2009-12", "2010-01"],
            freq="M"
        ),
        "Revenue": [350.0, 400.0]
    })

    pd.testing.assert_frame_equal(result, expected)

    assert result["Month"].isna().sum() == 0

def test_calculate_monthly_revenue_invalid_dates():

    df = pd.DataFrame({
        "InvoiceDate": [
            "2009-12-01 09:30:00",
            "invalid_date",
            "2010-01-20 11:20:00"
        ],
        "Quantity": [2, 3, 4],
        "Price": [100.0, 50.0, 100.0]
    })

    with pytest.raises(ValueError):
        calculate_monthly_revenue(df)

def test_calculate_monthly_revenue_empty_dataframe():

    df = pd.DataFrame(columns=[
        "InvoiceDate",
        "Quantity",
        "Price"
    ])

    result = calculate_monthly_revenue(df)

    assert isinstance(result, pd.DataFrame)

    assert result.empty

    assert list(result.columns) == [
        "Month",
        "Revenue"
    ]

@pytest.mark.parametrize(
    "missing_column",
    ["InvoiceDate", "Quantity", "Price"]
)
def test_calculate_monthly_revenue_missing_columns(
    missing_column
):

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2009-12-01 09:30:00",
            "2010-01-20 11:20:00"
        ]),
        "Quantity": [2, 4],
        "Price": [100.0, 50.0]
    })

    df = df.drop(columns=[missing_column])

    with pytest.raises(
        ValueError,
        match=f"Missing required column: {missing_column}"
    ):
        calculate_monthly_revenue(df)

def test_calculate_monthly_revenue_does_not_modify_original():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2009-12-01 09:30:00",
            "2009-12-15 14:45:00",
            "2010-01-20 11:20:00"
        ]),
        "Quantity": [2, 3, 4],
        "Price": [100.0, 50.0, 100.0]
    })

    original_df = df.copy(deep=True)

    calculate_monthly_revenue(df)

    pd.testing.assert_frame_equal(df, original_df)

def test_calculate_monthly_revenue_total_consistency():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2009-12-01 09:30:00",
            "2009-12-15 14:45:00",
            "2010-01-20 11:20:00",
            "2010-02-10 10:15:00"
        ]),
        "Quantity": [2, 3, 4, 5],
        "Price": [100.0, 50.0, 100.0, 60.0]
    })

    monthly_revenue = calculate_monthly_revenue(df)

    total_revenue = calculate_total_revenue(df)

    assert monthly_revenue["Revenue"].sum() == pytest.approx(
        total_revenue
    )

def test_generate_sales_summary_monthly_revenue_value():

    df = pd.DataFrame({
        "Invoice": [
            "INV001",
            "INV001",
            "INV002",
            "INV003"
        ],
        "Customer ID": [101, 101, 102, 103],
        "StockCode": ["P001", "P002", "P003", "P004"],
        "Description": ["Kalem", "Defter", "Silgi", "Cetvel"],
        "Quantity": [2, 3, 4, 5],
        "Price": [100.0, 50.0, 100.0, 60.0],
        "InvoiceDate": pd.to_datetime([
            "2009-12-01 09:30:00",
            "2009-12-01 09:30:00",
            "2010-01-20 11:20:00",
            "2010-02-10 10:15:00"
        ])
    })

    summary = generate_sales_summary(df)

    expected = [
        {"Month": "2009-12", "Revenue": 350.0},
        {"Month": "2010-01", "Revenue": 400.0},
        {"Month": "2010-02", "Revenue": 300.0}
    ]

    assert summary["monthly_revenue"] == expected

def test_generate_sales_summary_monthly_revenue_json_serializable():

    df = pd.DataFrame({
        "Invoice": ["INV001", "INV002"],
        "Customer ID": [101, 102],
        "StockCode": ["P001", "P002"],
        "Description": ["Kalem", "Defter"],
        "Quantity": [2, 4],
        "Price": [100.0, 50.0],
        "InvoiceDate": pd.to_datetime([
            "2009-12-01 09:30:00",
            "2010-01-20 11:20:00"
        ])
    })

    summary = generate_sales_summary(df)

    json_output = json.dumps(summary)

    restored_summary = json.loads(json_output)

    assert restored_summary["monthly_revenue"] == [
        {"Month": "2009-12", "Revenue": 200.0},
        {"Month": "2010-01", "Revenue": 200.0}
    ]

def test_calculate_monthly_orders():

    df = pd.DataFrame({
        "Invoice": [
            "INV001",
            "INV001",
            "INV002",
            "INV003",
            "INV003",
            "INV004",
            "INV005"
        ],
        "InvoiceDate": pd.to_datetime([
            "2009-12-01 09:30:00",
            "2009-12-01 09:30:00",
            "2009-12-15 14:45:00",
            "2010-01-10 11:20:00",
            "2010-01-10 11:20:00",
            "2010-01-20 10:15:00",
            "2010-01-25 15:30:00"
        ])
    })

    result = calculate_monthly_orders(df)

    expected = pd.DataFrame({
        "Month": pd.PeriodIndex(
            ["2009-12", "2010-01"],
            freq="M"
        ),
        "Orders": [2, 3]
    })

    pd.testing.assert_frame_equal(result, expected)

def test_calculate_monthly_orders_sorted_months():

    df = pd.DataFrame({
        "Invoice": [
            "INV004",
            "INV001",
            "INV003",
            "INV002"
        ],
        "InvoiceDate": pd.to_datetime([
            "2010-02-10 09:30:00",
            "2009-12-15 14:45:00",
            "2010-01-20 11:20:00",
            "2009-12-28 10:15:00"
        ])
    })

    result = calculate_monthly_orders(df)

    expected = pd.DataFrame({
        "Month": pd.PeriodIndex(
            ["2009-12", "2010-01", "2010-02"],
            freq="M"
        ),
        "Orders": [2, 1, 1]
    })

    pd.testing.assert_frame_equal(result, expected)

    assert result["Month"].is_monotonic_increasing

def test_calculate_monthly_orders_duplicate_invoices():

    df = pd.DataFrame({
        "Invoice": [
            "INV001",
            "INV001",
            "INV001",
            "INV002",
            "INV002",
            "INV002"
        ],
        "InvoiceDate": pd.to_datetime([
            "2009-12-01 09:30:00",
            "2009-12-01 09:30:00",
            "2009-12-01 09:30:00",
            "2010-01-20 11:20:00",
            "2010-01-20 11:20:00",
            "2010-01-20 11:20:00"
        ])
    })

    result = calculate_monthly_orders(df)

    expected = pd.DataFrame({
        "Month": pd.PeriodIndex(
            ["2009-12", "2010-01"],
            freq="M"
        ),
        "Orders": [1, 1]
    })

    pd.testing.assert_frame_equal(result, expected)

def test_calculate_monthly_orders_different_years():

    df = pd.DataFrame({
        "Invoice": [
            "INV001",
            "INV001",
            "INV002",
            "INV003",
            "INV004",
            "INV005"
        ],
        "InvoiceDate": pd.to_datetime([
            "2009-12-01 09:30:00",
            "2009-12-01 09:30:00",
            "2009-12-15 14:45:00",
            "2010-12-03 11:20:00",
            "2010-12-20 10:15:00",
            "2010-12-25 15:30:00"
        ])
    })

    result = calculate_monthly_orders(df)

    expected = pd.DataFrame({
        "Month": pd.PeriodIndex(
            ["2009-12", "2010-12"],
            freq="M"
        ),
        "Orders": [2, 3]
    })

    pd.testing.assert_frame_equal(result, expected)

def test_calculate_monthly_orders_missing_invoices():

    df = pd.DataFrame({
        "Invoice": [
            "INV001",
            None,
            "INV001",
            "INV002",
            None,
            "INV003"
        ],
        "InvoiceDate": pd.to_datetime([
            "2009-12-01 09:30:00",
            "2009-12-05 14:45:00",
            "2009-12-01 09:30:00",
            "2009-12-15 11:20:00",
            "2010-01-10 10:15:00",
            "2010-01-20 15:30:00"
        ])
    })

    result = calculate_monthly_orders(df)

    expected = pd.DataFrame({
        "Month": pd.PeriodIndex(
            ["2009-12", "2010-01"],
            freq="M"
        ),
        "Orders": [2, 1]
    })

    pd.testing.assert_frame_equal(result, expected)

def test_calculate_monthly_orders_missing_dates():

    df = pd.DataFrame({
        "Invoice": [
            "INV001",
            "INV002",
            "INV001",
            "INV003",
            "INV004",
            "INV005"
        ],
        "InvoiceDate": pd.to_datetime([
            "2009-12-01 09:30:00",
            None,
            "2009-12-01 09:30:00",
            "2009-12-15 14:45:00",
            "2010-01-20 11:20:00",
            None
        ])
    })

    result = calculate_monthly_orders(df)

    expected = pd.DataFrame({
        "Month": pd.PeriodIndex(
            ["2009-12", "2010-01"],
            freq="M"
        ),
        "Orders": [2, 1]
    })

    pd.testing.assert_frame_equal(result, expected)

    assert result["Month"].isna().sum() == 0

def test_calculate_monthly_orders_invalid_dates():

    df = pd.DataFrame({
        "Invoice": [
            "INV001",
            "INV002",
            "INV003"
        ],
        "InvoiceDate": [
            "2009-12-01 09:30:00",
            "invalid_date",
            "2010-01-20 11:20:00"
        ]
    })

    with pytest.raises(ValueError):
        calculate_monthly_orders(df)

def test_calculate_monthly_orders_empty_dataframe():

    df = pd.DataFrame(columns=[
        "Invoice",
        "InvoiceDate"
    ])

    result = calculate_monthly_orders(df)

    assert isinstance(result, pd.DataFrame)

    assert result.empty

    assert list(result.columns) == [
        "Month",
        "Orders"
    ]

@pytest.mark.parametrize(
    "missing_column",
    ["InvoiceDate", "Invoice"]
)
def test_calculate_monthly_orders_missing_columns(
    missing_column
):

    df = pd.DataFrame({
        "Invoice": [
            "INV001",
            "INV002",
            "INV003"
        ],
        "InvoiceDate": pd.to_datetime([
            "2009-12-01 09:30:00",
            "2009-12-15 14:45:00",
            "2010-01-20 11:20:00"
        ])
    })

    df = df.drop(columns=[missing_column])

    with pytest.raises(
        ValueError,
        match=f"Missing required column: {missing_column}"
    ):
        calculate_monthly_orders(df)

def test_calculate_monthly_orders_does_not_modify_original():

    df = pd.DataFrame({
        "Invoice": [
            "INV001",
            "INV001",
            "INV002",
            "INV003"
        ],
        "InvoiceDate": pd.to_datetime([
            "2009-12-01 09:30:00",
            "2009-12-01 09:30:00",
            "2009-12-15 14:45:00",
            "2010-01-20 11:20:00"
        ])
    })

    original_df = df.copy(deep=True)

    calculate_monthly_orders(df)

    pd.testing.assert_frame_equal(df, original_df)

def test_calculate_monthly_orders_total_consistency():

    df = pd.DataFrame({
        "Invoice": [
            "INV001",
            "INV001",
            "INV002",
            "INV003",
            "INV004",
            "INV005"
        ],
        "InvoiceDate": pd.to_datetime([
            "2009-12-01 09:30:00",
            "2009-12-01 09:30:00",
            "2009-12-15 14:45:00",
            "2010-01-20 11:20:00",
            "2010-01-25 10:15:00",
            "2010-02-10 15:30:00"
        ])
    })

    monthly_orders = calculate_monthly_orders(df)

    total_orders = calculate_total_orders(df)

    assert monthly_orders["Orders"].sum() == total_orders

def test_generate_sales_summary_monthly_orders_value():

    df = pd.DataFrame({
        "Invoice": [
            "INV001",
            "INV001",
            "INV002",
            "INV003",
            "INV004"
        ],
        "Customer ID": [
            101, 101, 102, 103, 104
        ],
        "StockCode": [
            "P001", "P002", "P003", "P004", "P005"
        ],
        "Description": [
            "Kalem", "Defter", "Silgi", "Cetvel", "Kitap"
        ],
        "Quantity": [2, 3, 4, 5, 6],
        "Price": [100.0, 50.0, 100.0, 60.0, 20.0],
        "InvoiceDate": pd.to_datetime([
            "2009-12-01 09:30:00",
            "2009-12-01 09:30:00",
            "2009-12-15 14:45:00",
            "2010-01-20 11:20:00",
            "2010-02-10 10:15:00"
        ])
    })

    summary = generate_sales_summary(df)

    expected = [
        {"Month": "2009-12", "Orders": 2},
        {"Month": "2010-01", "Orders": 1},
        {"Month": "2010-02", "Orders": 1}
    ]

    assert summary["monthly_orders"] == expected

def test_generate_sales_summary_monthly_orders_json_serializable():

    df = pd.DataFrame({
        "Invoice": [
            "INV001", "INV001", "INV002"
        ],
        "Customer ID": [101, 101, 102],
        "StockCode": ["P001", "P002", "P003"],
        "Description": ["Kalem", "Defter", "Silgi"],
        "Quantity": [2, 3, 4],
        "Price": [100.0, 50.0, 100.0],
        "InvoiceDate": pd.to_datetime([
            "2009-12-01 09:30:00",
            "2009-12-01 09:30:00",
            "2010-01-20 11:20:00"
        ])
    })

    summary = generate_sales_summary(df)

    json_output = json.dumps(summary)

    restored_summary = json.loads(json_output)

    expected = [
        {"Month": "2009-12", "Orders": 1},
        {"Month": "2010-01", "Orders": 1}
    ]

    assert restored_summary["monthly_orders"] == expected

def test_calculate_daily_orders():

    df = pd.DataFrame({
        "Invoice": [
            "INV001",
            "INV001",
            "INV002",
            "INV003",
            "INV004",
            "INV005",
            "INV006"
        ],
        "InvoiceDate": pd.to_datetime([
            "2009-12-01 09:30:00",
            "2009-12-01 09:30:00",
            "2009-12-01 14:45:00",
            "2009-12-02 11:20:00",
            "2009-12-03 10:15:00",
            "2009-12-03 16:30:00",
            "2009-12-03 17:45:00"
        ])
    })

    result = calculate_daily_orders(df)

    expected = pd.DataFrame({
        "Date": pd.to_datetime([
            "2009-12-01",
            "2009-12-02",
            "2009-12-03"
        ]),
        "Orders": [2, 1, 3]
    })

    pd.testing.assert_frame_equal(result, expected)

def test_calculate_daily_orders_sorted_dates():

    df = pd.DataFrame({
        "Invoice": [
            "INV004",
            "INV001",
            "INV003",
            "INV002"
        ],
        "InvoiceDate": pd.to_datetime([
            "2009-12-03 15:30:00",
            "2009-12-01 09:30:00",
            "2009-12-02 11:20:00",
            "2009-12-01 14:45:00"
        ])
    })

    result = calculate_daily_orders(df)

    expected = pd.DataFrame({
        "Date": pd.to_datetime([
            "2009-12-01",
            "2009-12-02",
            "2009-12-03"
        ]),
        "Orders": [2, 1, 1]
    })

    pd.testing.assert_frame_equal(result, expected)

    assert result["Date"].is_monotonic_increasing

def test_calculate_daily_orders_duplicate_invoices():

    df = pd.DataFrame({
        "Invoice": [
            "INV001",
            "INV001",
            "INV001",
            "INV002",
            "INV002",
            "INV002"
        ],
        "InvoiceDate": pd.to_datetime([
            "2009-12-01 09:30:00",
            "2009-12-01 09:30:00",
            "2009-12-01 09:30:00",
            "2009-12-02 11:20:00",
            "2009-12-02 11:20:00",
            "2009-12-02 11:20:00"
        ])
    })

    result = calculate_daily_orders(df)

    expected = pd.DataFrame({
        "Date": pd.to_datetime([
            "2009-12-01",
            "2009-12-02"
        ]),
        "Orders": [1, 1]
    })

    pd.testing.assert_frame_equal(result, expected)

def test_calculate_daily_orders_different_dates():

    df = pd.DataFrame({
        "Invoice": [
            "INV001",
            "INV002",
            "INV003",
            "INV004",
            "INV005",
            "INV006"
        ],
        "InvoiceDate": pd.to_datetime([
            "2009-12-01 09:30:00",
            "2009-12-01 14:45:00",
            "2010-01-01 11:20:00",
            "2010-12-01 10:15:00",
            "2010-12-01 13:30:00",
            "2010-12-01 16:45:00"
        ])
    })

    result = calculate_daily_orders(df)

    expected = pd.DataFrame({
        "Date": pd.to_datetime([
            "2009-12-01",
            "2010-01-01",
            "2010-12-01"
        ]),
        "Orders": [2, 1, 3]
    })

    pd.testing.assert_frame_equal(result, expected)

def test_calculate_daily_orders_missing_invoices():

    df = pd.DataFrame({
        "Invoice": [
            "INV001",
            None,
            "INV002",
            "INV003",
            None,
            "INV003"
        ],
        "InvoiceDate": pd.to_datetime([
            "2009-12-01 09:30:00",
            "2009-12-01 10:15:00",
            "2009-12-01 14:45:00",
            "2009-12-02 11:20:00",
            "2009-12-02 13:30:00",
            "2009-12-02 11:20:00"
        ])
    })

    result = calculate_daily_orders(df)

    expected = pd.DataFrame({
        "Date": pd.to_datetime([
            "2009-12-01",
            "2009-12-02"
        ]),
        "Orders": [2, 1]
    })

    pd.testing.assert_frame_equal(result, expected)

def test_calculate_daily_orders_missing_dates():

    df = pd.DataFrame({
        "Invoice": [
            "INV001",
            "INV002",
            "INV003",
            "INV004",
            "INV005"
        ],
        "InvoiceDate": pd.to_datetime([
            "2009-12-01 09:30:00",
            None,
            "2009-12-01 14:45:00",
            "2009-12-02 11:20:00",
            None
        ])
    })

    result = calculate_daily_orders(df)

    expected = pd.DataFrame({
        "Date": pd.to_datetime([
            "2009-12-01",
            "2009-12-02"
        ]),
        "Orders": [2, 1]
    })

    pd.testing.assert_frame_equal(result, expected)

def test_calculate_daily_orders_invalid_dates():

    df = pd.DataFrame({
        "Invoice": [
            "INV001",
            "INV002",
            "INV003"
        ],
        "InvoiceDate": [
            "2009-12-01 09:30:00",
            "invalid_date",
            "2009-12-02 11:20:00"
        ]
    })

    with pytest.raises(ValueError):
        calculate_daily_orders(df)

def test_calculate_daily_orders_empty_dataframe():

    df = pd.DataFrame(
        columns=["Invoice", "InvoiceDate"]
    )

    result = calculate_daily_orders(df)

    assert isinstance(result, pd.DataFrame)

    assert result.empty

    assert list(result.columns) == [
        "Date",
        "Orders"
    ]

@pytest.mark.parametrize(
    "missing_column",
    ["InvoiceDate", "Invoice"]
)
def test_calculate_daily_orders_missing_columns(
    missing_column
):

    df = pd.DataFrame({
        "Invoice": [
            "INV001",
            "INV002",
            "INV003"
        ],
        "InvoiceDate": pd.to_datetime([
            "2009-12-01 09:30:00",
            "2009-12-01 14:45:00",
            "2009-12-02 11:20:00"
        ])
    })

    df = df.drop(columns=[missing_column])

    with pytest.raises(
        ValueError,
        match=f"Missing required column: {missing_column}"
    ):
        calculate_daily_orders(df)

def test_calculate_daily_orders_does_not_modify_original():

    df = pd.DataFrame({
        "Invoice": [
            "INV001",
            "INV001",
            "INV002",
            "INV003"
        ],
        "InvoiceDate": pd.to_datetime([
            "2009-12-01 09:30:00",
            "2009-12-01 09:30:00",
            "2009-12-01 14:45:00",
            "2009-12-02 11:20:00"
        ])
    })

    original_df = df.copy(deep=True)

    calculate_daily_orders(df)

    pd.testing.assert_frame_equal(df, original_df)

def test_calculate_daily_orders_total_consistency():

    df = pd.DataFrame({
        "Invoice": [
            "INV001",
            "INV001",
            "INV002",
            "INV003",
            "INV004",
            "INV005"
        ],
        "InvoiceDate": pd.to_datetime([
            "2009-12-01 09:30:00",
            "2009-12-01 09:30:00",
            "2009-12-01 14:45:00",
            "2009-12-02 11:20:00",
            "2009-12-03 10:15:00",
            "2009-12-03 16:30:00"
        ])
    })

    daily_orders = calculate_daily_orders(df)

    total_daily_orders = daily_orders["Orders"].sum()

    total_orders = calculate_total_orders(df)

    assert total_daily_orders == total_orders

def test_generate_sales_summary_daily_orders_value():

    df = pd.DataFrame({
        "Invoice": [
            "INV001",
            "INV001",
            "INV002",
            "INV003",
            "INV004"
        ],
        "Customer ID": [101, 101, 102, 103, 104],
        "StockCode": [
            "P001", "P002", "P003", "P004", "P005"
        ],
        "Description": [
            "Kalem", "Defter", "Silgi", "Cetvel", "Kitap"
        ],
        "Quantity": [5, 3, 2, 4, 6],
        "Price": [10.0, 20.0, 5.0, 15.0, 30.0],
        "InvoiceDate": pd.to_datetime([
            "2009-12-01 09:30:00",
            "2009-12-01 09:30:00",
            "2009-12-01 14:45:00",
            "2009-12-02 11:20:00",
            "2009-12-03 10:15:00"
        ])
    })

    summary = generate_sales_summary(df)

    expected = [
        {"Date": "2009-12-01", "Orders": 2},
        {"Date": "2009-12-02", "Orders": 1},
        {"Date": "2009-12-03", "Orders": 1}
    ]

    assert summary["daily_orders"] == expected

def test_generate_sales_summary_daily_orders_json_serializable():

    df = pd.DataFrame({
        "Invoice": [
            "INV001",
            "INV001",
            "INV002",
            "INV003"
        ],
        "Customer ID": [101, 101, 102, 103],
        "StockCode": [
            "P001", "P002", "P003", "P004"
        ],
        "Description": [
            "Kalem", "Defter", "Silgi", "Cetvel"
        ],
        "Quantity": [5, 3, 2, 4],
        "Price": [10.0, 20.0, 5.0, 15.0],
        "InvoiceDate": pd.to_datetime([
            "2009-12-01 09:30:00",
            "2009-12-01 09:30:00",
            "2009-12-01 14:45:00",
            "2009-12-02 11:20:00"
        ])
    })

    summary = generate_sales_summary(df)

    json_data = json.dumps(summary)

    loaded_summary = json.loads(json_data)

    expected = [
        {"Date": "2009-12-01", "Orders": 2},
        {"Date": "2009-12-02", "Orders": 1}
    ]

    assert loaded_summary["daily_orders"] == expected

def test_calculate_monthly_average_order_value():

    df = pd.DataFrame({
        "Invoice": [
            "INV001",
            "INV001",
            "INV002",
            "INV003",
            "INV004"
        ],
        "Quantity": [2, 3, 5, 4, 6],
        "Price": [100.0, 100.0, 100.0, 100.0, 100.0],
        "InvoiceDate": pd.to_datetime([
            "2009-12-01",
            "2009-12-01",
            "2009-12-15",
            "2010-01-05",
            "2010-01-20"
        ])
    })

    result = calculate_monthly_average_order_value(df)

    expected = pd.DataFrame({
        "Month": pd.PeriodIndex(
            ["2009-12", "2010-01"],
            freq="M"
        ),
        "AOV": [500.0, 500.0]
    })

    pd.testing.assert_frame_equal(result, expected)

def test_calculate_monthly_average_order_value_sorted_months():

    df = pd.DataFrame({
        "Invoice": [
            "INV001",
            "INV002",
            "INV003",
            "INV004"
        ],
        "Quantity": [3, 2, 4, 6],
        "Price": [100.0, 100.0, 100.0, 100.0],
        "InvoiceDate": pd.to_datetime([
            "2010-02-10",
            "2009-12-01",
            "2010-01-15",
            "2009-12-20"
        ])
    })

    result = calculate_monthly_average_order_value(df)

    expected = pd.DataFrame({
        "Month": pd.PeriodIndex(
            ["2009-12", "2010-01", "2010-02"],
            freq="M"
        ),
        "AOV": [400.0, 400.0, 300.0]
    })

    pd.testing.assert_frame_equal(result, expected)

    assert result["Month"].is_monotonic_increasing

def test_calculate_monthly_average_order_value_different_months():

    df = pd.DataFrame({
        "Invoice": [
            "INV001",
            "INV002",
            "INV003",
            "INV004",
            "INV005",
            "INV006"
        ],
        "Quantity": [2, 4, 6, 8, 10, 12],
        "Price": [100.0] * 6,
        "InvoiceDate": pd.to_datetime([
            "2009-12-01",
            "2009-12-15",
            "2010-01-05",
            "2010-01-20",
            "2010-02-10",
            "2010-02-25"
        ])
    })

    result = calculate_monthly_average_order_value(df)

    expected = pd.DataFrame({
        "Month": pd.PeriodIndex(
            ["2009-12", "2010-01", "2010-02"],
            freq="M"
        ),
        "AOV": [300.0, 700.0, 1100.0]
    })

    pd.testing.assert_frame_equal(result, expected)

def test_calculate_monthly_average_order_value_rounding():

    df = pd.DataFrame({
        "Invoice": [
            "INV001",
            "INV002",
            "INV003",
            "INV004",
            "INV005",
            "INV006"
        ],
        "Quantity": [1, 1, 1, 1, 1, 1],
        "Price": [
            100.0, 100.0, 100.0,
            100.0, 100.0, 102.0
        ],
        "InvoiceDate": pd.to_datetime([
            "2009-12-01",
            "2009-12-10",
            "2009-12-20",
            "2010-01-05",
            "2010-01-15",
            "2010-01-25"
        ])
    })

    df.loc[2, "Price"] = 101.0

    result = calculate_monthly_average_order_value(df)

    expected = pd.DataFrame({
        "Month": pd.PeriodIndex(
            ["2009-12", "2010-01"],
            freq="M"
        ),
        "AOV": [100.33, 100.67]
    })

    pd.testing.assert_frame_equal(result, expected)

def test_calculate_monthly_average_order_value_duplicate_invoices():

    df = pd.DataFrame({
        "Invoice": [
            "INV001",
            "INV001",
            "INV001",
            "INV002",
            "INV002",
            "INV002"
        ],
        "Quantity": [2, 3, 4, 1, 2, 3],
        "Price": [100.0] * 6,
        "InvoiceDate": pd.to_datetime([
            "2009-12-01",
            "2009-12-01",
            "2009-12-01",
            "2010-01-05",
            "2010-01-05",
            "2010-01-05"
        ])
    })

    result = calculate_monthly_average_order_value(df)

    expected = pd.DataFrame({
        "Month": pd.PeriodIndex(
            ["2009-12", "2010-01"],
            freq="M"
        ),
        "AOV": [900.0, 600.0]
    })

    pd.testing.assert_frame_equal(result, expected)

def test_calculate_monthly_average_order_value_missing_invoices():

    df = pd.DataFrame({
        "Invoice": [
            "INV001",
            None,
            "INV002",
            "INV003",
            None
        ],
        "Quantity": [2, 3, 5, 4, 2],
        "Price": [100.0] * 5,
        "InvoiceDate": pd.to_datetime([
            "2009-12-01",
            "2009-12-10",
            "2009-12-20",
            "2010-01-05",
            "2010-01-15"
        ])
    })

    result = calculate_monthly_average_order_value(df)

    expected = pd.DataFrame({
        "Month": pd.PeriodIndex(
            ["2009-12", "2010-01"],
            freq="M"
        ),
        "AOV": [500.0, 600.0]
    })

    pd.testing.assert_frame_equal(result, expected)

def test_calculate_monthly_average_order_value_zero_orders():

    df = pd.DataFrame({
        "Invoice": [None, None, "INV001", "INV002"],
        "Quantity": [2, 3, 4, 6],
        "Price": [100.0] * 4,
        "InvoiceDate": pd.to_datetime([
            "2009-12-01",
            "2009-12-15",
            "2010-01-05",
            "2010-01-20"
        ])
    })

    result = calculate_monthly_average_order_value(df)

    expected = pd.DataFrame({
        "Month": pd.PeriodIndex(
            ["2009-12", "2010-01"],
            freq="M"
        ),
        "AOV": [0.0, 500.0]
    })

    pd.testing.assert_frame_equal(result, expected)

def test_calculate_monthly_average_order_value_missing_dates():

    df = pd.DataFrame({
        "Invoice": [
            "INV001",
            "INV002",
            "INV003",
            "INV004",
            "INV005"
        ],
        "Quantity": [2, 10, 4, 6, 20],
        "Price": [100.0] * 5,
        "InvoiceDate": pd.to_datetime([
            "2009-12-01",
            None,
            "2009-12-15",
            "2010-01-05",
            None
        ])
    })

    result = calculate_monthly_average_order_value(df)

    expected = pd.DataFrame({
        "Month": pd.PeriodIndex(
            ["2009-12", "2010-01"],
            freq="M"
        ),
        "AOV": [300.0, 600.0]
    })

    pd.testing.assert_frame_equal(result, expected)

def test_calculate_monthly_average_order_value_invalid_dates():

    df = pd.DataFrame({
        "Invoice": [
            "INV001",
            "INV002",
            "INV003"
        ],
        "Quantity": [2, 4, 6],
        "Price": [100.0] * 3,
        "InvoiceDate": [
            "2009-12-01",
            "invalid_date",
            "2010-01-05"
        ]
    })

    with pytest.raises(ValueError):
        calculate_monthly_average_order_value(df)

def test_calculate_monthly_average_order_value_empty_dataframe():

    df = pd.DataFrame(columns=[
        "Invoice",
        "Quantity",
        "Price",
        "InvoiceDate"
    ])

    result = calculate_monthly_average_order_value(df)

    assert isinstance(result, pd.DataFrame)

    assert result.empty

    assert list(result.columns) == ["Month", "AOV"]

@pytest.mark.parametrize("missing_column", [
    "Invoice",
    "Quantity",
    "Price",
    "InvoiceDate"
])
def test_calculate_monthly_average_order_value_missing_columns(
    missing_column
):

    df = pd.DataFrame({
        "Invoice": ["INV001", "INV002"],
        "Quantity": [2, 4],
        "Price": [100.0, 200.0],
        "InvoiceDate": pd.to_datetime([
            "2009-12-01",
            "2010-01-05"
        ])
    })

    df = df.drop(columns=[missing_column])

    with pytest.raises(
        ValueError,
        match=f"Missing required column: {missing_column}"
    ):
        calculate_monthly_average_order_value(df)

def test_calculate_monthly_average_order_value_does_not_modify_original():

    df = pd.DataFrame({
        "Invoice": [
            "INV001",
            "INV001",
            "INV002",
            "INV003"
        ],
        "Quantity": [2, 3, 4, 6],
        "Price": [100.0] * 4,
        "InvoiceDate": pd.to_datetime([
            "2009-12-01",
            "2009-12-01",
            "2009-12-15",
            "2010-01-05"
        ])
    })

    original_df = df.copy(deep=True)

    calculate_monthly_average_order_value(df)

    pd.testing.assert_frame_equal(df, original_df)

def test_calculate_monthly_average_order_value_consistency():

    df = pd.DataFrame({
        "Invoice": [
            "INV001",
            "INV001",
            "INV002",
            "INV003",
            "INV004",
            "INV005"
        ],
        "Quantity": [2, 3, 5, 6, 8, 10],
        "Price": [100.0] * 6,
        "InvoiceDate": pd.to_datetime([
            "2009-12-01",
            "2009-12-01",
            "2009-12-15",
            "2010-01-05",
            "2010-01-15",
            "2010-01-25"
        ])
    })

    monthly_aov = calculate_monthly_average_order_value(df)

    monthly_orders = calculate_monthly_orders(df)

    combined = pd.merge(
        monthly_aov,
        monthly_orders,
        on="Month"
    )

    weighted_aov = (
        (combined["AOV"] * combined["Orders"]).sum()
        / combined["Orders"].sum()
    )

    overall_aov = calculate_average_order_value(df)

    assert weighted_aov == pytest.approx(
        overall_aov,
        abs=0.01
    )

def test_generate_sales_summary_monthly_aov_value():

    df = pd.DataFrame({
        "Invoice": [
            "INV001",
            "INV001",
            "INV002",
            "INV003",
            "INV004"
        ],
        "Customer ID": [101, 101, 102, 103, 104],
        "StockCode": [
            "P001", "P002", "P003", "P004", "P005"
        ],
        "Description": [
            "Kalem", "Defter", "Silgi", "Cetvel", "Kitap"
        ],
        "Quantity": [2, 3, 5, 6, 8],
        "Price": [100.0] * 5,
        "InvoiceDate": pd.to_datetime([
            "2009-12-01",
            "2009-12-01",
            "2009-12-15",
            "2010-01-05",
            "2010-01-20"
        ])
    })

    summary = generate_sales_summary(df)

    expected = [
        {"Month": "2009-12", "AOV": 500.0},
        {"Month": "2010-01", "AOV": 700.0}
    ]

    assert summary["monthly_aov"] == expected

def test_generate_sales_summary_monthly_aov_json_serializable():

    df = pd.DataFrame({
        "Invoice": [
            "INV001",
            "INV001",
            "INV002",
            "INV003"
        ],
        "Customer ID": [101, 101, 102, 103],
        "StockCode": ["P001", "P002", "P003", "P004"],
        "Description": [
            "Kalem", "Defter", "Silgi", "Cetvel"
        ],
        "Quantity": [2, 3, 4, 8],
        "Price": [100.0] * 4,
        "InvoiceDate": pd.to_datetime([
            "2009-12-01",
            "2009-12-01",
            "2009-12-15",
            "2010-01-05"
        ])
    })

    summary = generate_sales_summary(df)

    json_output = json.dumps(summary)

    restored_summary = json.loads(json_output)

    expected = [
        {"Month": "2009-12", "AOV": 450.0},
        {"Month": "2010-01", "AOV": 800.0}
    ]

    assert restored_summary["monthly_aov"] == expected

def test_calculate_monthly_units_sold():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2009-12-01",
            "2009-12-15",
            "2009-12-20",
            "2010-01-05",
            "2010-01-20"
        ]),
        "Quantity": [5, 3, 7, 4, 6]
    })

    result = calculate_monthly_units_sold(df)

    expected = pd.DataFrame({
        "Month": pd.PeriodIndex([
            "2009-12",
            "2010-01"
        ], freq="M"),
        "Units": [15, 10]
    })

    pd.testing.assert_frame_equal(result, expected)

def test_calculate_monthly_units_sold_sorted_months():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2010-02-10",
            "2009-12-01",
            "2010-01-15",
            "2009-12-20",
            "2010-02-25"
        ]),
        "Quantity": [8, 5, 4, 7, 6]
    })

    result = calculate_monthly_units_sold(df)

    expected = pd.DataFrame({
        "Month": pd.PeriodIndex([
            "2009-12",
            "2010-01",
            "2010-02"
        ], freq="M"),
        "Units": [12, 4, 14]
    })

    pd.testing.assert_frame_equal(result, expected)

    assert result["Month"].is_monotonic_increasing

def test_calculate_monthly_units_sold_different_years():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2009-12-01",
            "2009-12-15",
            "2010-12-05",
            "2010-12-20",
            "2011-12-10",
            "2011-12-25"
        ]),
        "Quantity": [5, 10, 20, 30, 40, 60]
    })

    result = calculate_monthly_units_sold(df)

    expected = pd.DataFrame({
        "Month": pd.PeriodIndex([
            "2009-12",
            "2010-12",
            "2011-12"
        ], freq="M"),
        "Units": [15, 50, 100]
    })

    pd.testing.assert_frame_equal(result, expected)

def test_calculate_monthly_units_sold_missing_dates():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2009-12-01",
            None,
            "2009-12-15",
            "2010-01-05",
            None
        ]),
        "Quantity": [5, 100, 10, 20, 200]
    })

    result = calculate_monthly_units_sold(df)

    expected = pd.DataFrame({
        "Month": pd.PeriodIndex([
            "2009-12",
            "2010-01"
        ], freq="M"),
        "Units": [15, 20]
    })

    pd.testing.assert_frame_equal(result, expected)

def test_calculate_monthly_units_sold_invalid_dates():

    df = pd.DataFrame({
        "InvoiceDate": [
            "2009-12-01",
            "invalid_date",
            "2010-01-05"
        ],
        "Quantity": [5, 10, 20]
    })

    with pytest.raises(ValueError):
        calculate_monthly_units_sold(df)

def test_calculate_monthly_units_sold_empty_dataframe():

    df = pd.DataFrame(
        columns=["InvoiceDate", "Quantity"]
    )

    result = calculate_monthly_units_sold(df)

    assert isinstance(result, pd.DataFrame)

    assert result.empty

    assert list(result.columns) == ["Month", "Units"]

@pytest.mark.parametrize(
    "missing_column",
    ["InvoiceDate", "Quantity"]
)
def test_calculate_monthly_units_sold_missing_columns(
    missing_column
):

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2009-12-01",
            "2010-01-05"
        ]),
        "Quantity": [5, 10]
    })

    df = df.drop(columns=[missing_column])

    with pytest.raises(
        ValueError,
        match=f"Missing required column: {missing_column}"
    ):
        calculate_monthly_units_sold(df)

def test_calculate_monthly_units_sold_does_not_modify_original():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2010-01-05",
            "2009-12-01",
            "2009-12-15",
            "2010-01-20"
        ]),
        "Quantity": [4, 5, 10, 6]
    })

    original_df = df.copy(deep=True)

    calculate_monthly_units_sold(df)

    pd.testing.assert_frame_equal(df, original_df)

def test_calculate_monthly_units_sold_consistency():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2009-12-01",
            "2009-12-15",
            "2010-01-05",
            "2010-01-20",
            "2010-02-10",
            "2010-02-25"
        ]),
        "Quantity": [5, 10, 20, 30, 40, 60]
    })

    monthly_units = calculate_monthly_units_sold(df)

    total_monthly_units = monthly_units["Units"].sum()

    total_units = calculate_total_units_sold(df)

    assert total_monthly_units == total_units

def test_generate_sales_summary_monthly_units_sold_value():

    df = pd.DataFrame({
        "Invoice": [
            "INV001",
            "INV001",
            "INV002",
            "INV003",
            "INV004"
        ],
        "Customer ID": [101, 101, 102, 103, 104],
        "StockCode": [
            "P001", "P002", "P003", "P004", "P005"
        ],
        "Description": [
            "Kalem", "Defter", "Silgi", "Cetvel", "Kitap"
        ],
        "Quantity": [5, 3, 7, 4, 6],
        "Price": [10.0, 20.0, 5.0, 15.0, 30.0],
        "InvoiceDate": pd.to_datetime([
            "2009-12-01",
            "2009-12-01",
            "2009-12-15",
            "2010-01-05",
            "2010-01-20"
        ])
    })

    summary = generate_sales_summary(df)

    expected = [
        {"Month": "2009-12", "Units": 15},
        {"Month": "2010-01", "Units": 10}
    ]

    assert summary["monthly_units_sold"] == expected

def test_generate_sales_summary_monthly_units_sold_json():

    df = pd.DataFrame({
        "Invoice": [
            "INV001", "INV001", "INV002", "INV003"
        ],
        "Customer ID": [101, 101, 102, 103],
        "StockCode": ["P001", "P002", "P003", "P004"],
        "Description": ["Kalem", "Defter", "Silgi", "Cetvel"],
        "Quantity": [5, 3, 7, 10],
        "Price": [10.0, 20.0, 5.0, 15.0],
        "InvoiceDate": pd.to_datetime([
            "2009-12-01",
            "2009-12-01",
            "2009-12-15",
            "2010-01-05"
        ])
    })

    summary = generate_sales_summary(df)

    json_output = json.dumps(summary)

    restored_summary = json.loads(json_output)

    expected = [
        {"Month": "2009-12", "Units": 15},
        {"Month": "2010-01", "Units": 10}
    ]

    assert restored_summary["monthly_units_sold"] == expected

def test_calculate_monthly_revenue_growth_positive():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2009-12-01",
            "2009-12-15",
            "2010-01-05",
            "2010-01-20"
        ]),
        "Quantity": [4, 6, 7, 8],
        "Price": [100.0, 100.0, 100.0, 100.0]
    })

    result = calculate_monthly_revenue_growth(df)

    expected = pd.DataFrame({
        "Month": pd.PeriodIndex([
            "2009-12",
            "2010-01"
        ], freq="M"),
        "GrowthRate": [float("nan"), 50.0]
    })

    pd.testing.assert_frame_equal(result, expected)

def test_calculate_monthly_revenue_growth_negative():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2009-12-01",
            "2009-12-15",
            "2010-01-05",
            "2010-01-20"
        ]),
        "Quantity": [8, 12, 5, 10],
        "Price": [100.0, 100.0, 100.0, 100.0]
    })

    result = calculate_monthly_revenue_growth(df)

    expected = pd.DataFrame({
        "Month": pd.PeriodIndex([
            "2009-12",
            "2010-01"
        ], freq="M"),
        "GrowthRate": [float("nan"), -25.0]
    })

    pd.testing.assert_frame_equal(result, expected)

def test_calculate_monthly_revenue_growth_zero():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2009-12-01",
            "2009-12-15",
            "2010-01-05",
            "2010-01-20"
        ]),
        "Quantity": [4, 6, 3, 7],
        "Price": [100.0, 100.0, 100.0, 100.0]
    })

    result = calculate_monthly_revenue_growth(df)

    expected = pd.DataFrame({
        "Month": pd.PeriodIndex([
            "2009-12",
            "2010-01"
        ], freq="M"),
        "GrowthRate": [float("nan"), 0.0]
    })

    pd.testing.assert_frame_equal(result, expected)

def test_calculate_monthly_revenue_growth_single_month():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2009-12-01",
            "2009-12-15",
            "2009-12-25"
        ]),
        "Quantity": [5, 10, 15],
        "Price": [100.0, 100.0, 100.0]
    })

    result = calculate_monthly_revenue_growth(df)

    expected = pd.DataFrame({
        "Month": pd.PeriodIndex([
            "2009-12"
        ], freq="M"),
        "GrowthRate": [float("nan")]
    })

    pd.testing.assert_frame_equal(result, expected)

    assert pd.isna(result.loc[0, "GrowthRate"])

def test_calculate_monthly_revenue_growth_zero_previous_revenue():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2009-12-01",
            "2010-01-05",
            "2010-02-10"
        ]),
        "Quantity": [0, 10, 15],
        "Price": [100.0, 100.0, 100.0]
    })

    result = calculate_monthly_revenue_growth(df)

    expected = pd.DataFrame({
        "Month": pd.PeriodIndex([
            "2009-12",
            "2010-01",
            "2010-02"
        ], freq="M"),
        "GrowthRate": [
            float("nan"),
            float("nan"),
            50.0
        ]
    })

    pd.testing.assert_frame_equal(result, expected)

def test_calculate_monthly_revenue_growth_missing_month():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2009-12-01",
            "2010-01-05",
            "2010-03-10",
            "2010-04-15"
        ]),
        "Quantity": [10, 15, 30, 45],
        "Price": [100.0, 100.0, 100.0, 100.0]
    })

    result = calculate_monthly_revenue_growth(df)

    expected = pd.DataFrame({
        "Month": pd.PeriodIndex([
            "2009-12",
            "2010-01",
            "2010-03",
            "2010-04"
        ], freq="M"),
        "GrowthRate": [
            float("nan"),
            50.0,
            float("nan"),
            50.0
        ]
    })

    pd.testing.assert_frame_equal(result, expected)

def test_calculate_monthly_revenue_growth_sorted_months():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2010-02-10",
            "2009-12-01",
            "2010-01-05",
            "2009-12-15"
        ]),
        "Quantity": [30, 4, 20, 6],
        "Price": [100.0, 100.0, 100.0, 100.0]
    })

    result = calculate_monthly_revenue_growth(df)

    expected = pd.DataFrame({
        "Month": pd.PeriodIndex([
            "2009-12",
            "2010-01",
            "2010-02"
        ], freq="M"),
        "GrowthRate": [
            float("nan"),
            100.0,
            50.0
        ]
    })

    pd.testing.assert_frame_equal(result, expected)

    assert result["Month"].is_monotonic_increasing

def test_calculate_monthly_revenue_growth_rounding():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2009-12-01",
            "2010-01-05",
            "2010-02-10"
        ]),
        "Quantity": [3, 4, 3],
        "Price": [100.0, 100.0, 100.0]
    })

    result = calculate_monthly_revenue_growth(df)

    expected = pd.DataFrame({
        "Month": pd.PeriodIndex([
            "2009-12",
            "2010-01",
            "2010-02"
        ], freq="M"),
        "GrowthRate": [
            float("nan"),
            33.33,
            -25.0
        ]
    })

    pd.testing.assert_frame_equal(result, expected)

def test_calculate_monthly_revenue_growth_empty_dataframe():

    df = pd.DataFrame(
        columns=["InvoiceDate", "Quantity", "Price"]
    )

    result = calculate_monthly_revenue_growth(df)

    assert isinstance(result, pd.DataFrame)

    assert result.empty

    assert list(result.columns) == ["Month", "GrowthRate"]

def test_calculate_monthly_revenue_growth_missing_dates():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2009-12-01",
            None,
            "2009-12-15",
            "2010-01-05",
            None,
            "2010-02-10"
        ]),
        "Quantity": [4, 100, 6, 15, 200, 30],
        "Price": [100.0] * 6
    })

    result = calculate_monthly_revenue_growth(df)

    expected = pd.DataFrame({
        "Month": pd.PeriodIndex([
            "2009-12",
            "2010-01",
            "2010-02"
        ], freq="M"),
        "GrowthRate": [
            float("nan"),
            50.0,
            100.0
        ]
    })

    pd.testing.assert_frame_equal(result, expected)

def test_calculate_monthly_revenue_growth_invalid_dates():

    df = pd.DataFrame({
        "InvoiceDate": [
            "2009-12-01",
            "invalid_date",
            "2010-01-05"
        ],
        "Quantity": [10, 20, 15],
        "Price": [100.0, 100.0, 100.0]
    })

    with pytest.raises(ValueError):
        calculate_monthly_revenue_growth(df)

@pytest.mark.parametrize(
    "missing_column",
    ["InvoiceDate", "Quantity", "Price"]
)
def test_calculate_monthly_revenue_growth_missing_column(
    missing_column
):

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2009-12-01",
            "2010-01-05"
        ]),
        "Quantity": [10, 15],
        "Price": [100.0, 100.0]
    })

    df = df.drop(columns=[missing_column])

    with pytest.raises(
        ValueError,
        match=f"Missing required column: {missing_column}"
    ):
        calculate_monthly_revenue_growth(df)

def test_calculate_monthly_revenue_growth_does_not_modify_dataframe():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2010-01-05",
            "2009-12-01",
            "2009-12-15",
            "2010-02-10"
        ]),
        "Quantity": [15, 4, 6, 30],
        "Price": [100.0, 100.0, 100.0, 100.0]
    })

    original_df = df.copy(deep=True)

    calculate_monthly_revenue_growth(df)

    pd.testing.assert_frame_equal(df, original_df)

def test_generate_sales_summary_monthly_revenue_growth():

    df = pd.DataFrame({
        "Invoice": [
            "INV001", "INV001", "INV002",
            "INV003", "INV004"
        ],
        "Customer ID": [101, 101, 102, 103, 104],
        "StockCode": ["P001", "P002", "P003", "P004", "P005"],
        "Description": [
            "Kalem", "Defter", "Silgi", "Cetvel", "Kitap"
        ],
        "Quantity": [4, 3, 3, 15, 12],
        "Price": [100.0] * 5,
        "InvoiceDate": pd.to_datetime([
            "2009-12-01",
            "2009-12-01",
            "2009-12-15",
            "2010-01-05",
            "2010-02-10"
        ])
    })

    summary = generate_sales_summary(df)

    expected = [
        {
            "Month": "2009-12",
            "GrowthRate": None,
            "GrowthStatus": "no_previous_month",
            "IsComparable": False
        },
        {
            "Month": "2010-01",
            "GrowthRate": 50.0,
            "GrowthStatus": "comparable",
            "IsComparable": True
        },
        {
            "Month": "2010-02",
            "GrowthRate": -20.0,
            "GrowthStatus": "partial_period",
            "IsComparable": False
        }
    ]

    assert summary["monthly_revenue_growth"] == expected

def test_generate_sales_summary_monthly_revenue_growth_json_serializable():

    df = pd.DataFrame({
        "Invoice": [
            "INV001", "INV001", "INV002", "INV003"
        ],
        "Customer ID": [101, 101, 102, 103],
        "StockCode": ["P001", "P002", "P003", "P004"],
        "Description": [
            "Kalem", "Defter", "Silgi", "Cetvel"
        ],
        "Quantity": [4, 6, 15, 15],
        "Price": [100.0] * 4,
        "InvoiceDate": pd.to_datetime([
            "2009-12-01",
            "2009-12-01",
            "2010-01-05",
            "2010-02-10"
        ])
    })

    summary = generate_sales_summary(df)

    json_output = json.dumps(
        summary,
        allow_nan=False
    )

    restored_summary = json.loads(json_output)

    expected = [
        {
            "Month": "2009-12",
            "GrowthRate": None,
            "GrowthStatus": "no_previous_month",
            "IsComparable": False
        },
        {
            "Month": "2010-01",
            "GrowthRate": 50.0,
            "GrowthStatus": "comparable",
            "IsComparable": True
        },
        {
            "Month": "2010-02",
            "GrowthRate": 0.0,
            "GrowthStatus": "partial_period",
            "IsComparable": False
        }
    ]

    assert restored_summary["monthly_revenue_growth"] == expected

    assert restored_summary == summary

def test_top_revenue_products_rounding():
    df = pd.DataFrame({
        "StockCode": ["A01", "A01", "B02"],
        "Description": ["Kalem", "Kalem", "Defter"],
        "Quantity": [3, 2, 1],
        "Price": [0.1, 0.2, 1.23456],
    })

    result = get_top_revenue_products(df)

    assert result["Revenue"].tolist() == [
        1.23, 0.70
    ]

@pytest.mark.parametrize(
    "function",
    [
        get_top_selling_products,
        get_top_revenue_products,
        get_top_revenue_customers,
    ],
)

@pytest.mark.parametrize(
    "top_n",
    [1.5, "5", True, False, None],
)
def test_ranking_rejects_invalid_top_n_types(
    function, top_n
):
    df = pd.DataFrame({
        "StockCode": ["A01", "B02"],
        "Description": ["Kalem", "Defter"],
        "Customer ID": [101, 102],
        "Quantity": [5, 10],
        "Price": [10.0, 20.0],
    })

    with pytest.raises(ValueError, match="top_n"):
        function(df, top_n=top_n)


def test_top_revenue_products_missing_description():
    df = pd.DataFrame({
        "StockCode": ["A01", "B02", "B02"],
        "Description": ["Kalem", None, None],
        "Quantity": [5, 10, 2],
        "Price": [10.0, 20.0, 20.0],
    })

    result = get_top_revenue_products(df)

    assert len(result) == 2
    assert result.loc[0, "StockCode"] == "B02"
    assert pd.isna(result.loc[0, "Description"])
    assert result.loc[0, "Revenue"] == 240.0
    assert result["Revenue"].sum() == 290.0

@pytest.mark.parametrize(
    "missing_value",
    [None, float("nan"), pd.NA, pd.NaT],
)
def test_dataframe_to_records_missing_values(missing_value):
    df = pd.DataFrame({
        "Value": [missing_value]
    })

    result = dataframe_to_records(df)

    assert result == [{"Value": None}]


def test_dataframe_to_records_valid_values():
    df = pd.DataFrame({
        "Product": ["Kalem", "Defter"],
        "Revenue": [100.50, 200.75],
        "Quantity": [5, 10],
    })

    result = dataframe_to_records(df)

    assert result == [
        {
            "Product": "Kalem",
            "Revenue": 100.50,
            "Quantity": 5,
        },
        {
            "Product": "Defter",
            "Revenue": 200.75,
            "Quantity": 10,
        },
    ]


def test_dataframe_to_records_empty():
    df = pd.DataFrame(columns=["Value"])

    assert dataframe_to_records(df) == []


def test_dataframe_to_records_no_mutation():
    df = pd.DataFrame({
        "Revenue": [100.0, float("nan")]
    })

    original_df = df.copy(deep=True)

    dataframe_to_records(df)

    pd.testing.assert_frame_equal(df, original_df)


def test_dataframe_to_records_strict_json():
    df = pd.DataFrame({
        "Description": ["Kalem", None],
        "Revenue": [100.0, float("nan")],
    })

    records = dataframe_to_records(df)

    json_string = json.dumps(
        records,
        allow_nan=False
    )

    assert json.loads(json_string) == records


def test_sales_summary_missing_description_json():
    df = pd.DataFrame({
        "Invoice": ["INV001", "INV002"],
        "Customer ID": [101, 102],
        "StockCode": ["A01", "B02"],
        "Description": ["Kalem", None],
        "Quantity": [5, 10],
        "Price": [10.0, 20.0],
        "InvoiceDate": pd.to_datetime([
            "2009-12-01",
            "2010-01-01",
        ]),
    })

    summary = generate_sales_summary(df)

    top_product = summary["top_revenue_products"][0]

    assert top_product["StockCode"] == "B02"
    assert top_product["Description"] is None
    assert top_product["Revenue"] == 200.0

    json_string = json.dumps(
        summary,
        allow_nan=False
    )

    assert json.loads(json_string) == summary

@pytest.mark.parametrize(
    "stock_code",
    [
        "POST",
        "DOT",
        "M",
        "BANK CHARGES",
        "D",
        "C2",
        "post",
        " Post ",
        None,
        "",
        "   ",
    ],
)
def test_filter_product_records_excluded_codes(stock_code):
    df = pd.DataFrame({
        "StockCode": ["A01", stock_code],
        "Quantity": [5, 10],
    })

    result = filter_product_records(df)

    assert len(result) == 1
    assert result["StockCode"].tolist() == ["A01"]


def test_filter_product_records_valid_products():
    df = pd.DataFrame({
        "StockCode": ["A01", "84879", "POST01"],
        "Quantity": [5, 10, 15],
    })

    result = filter_product_records(df)

    pd.testing.assert_frame_equal(result, df)


def test_filter_product_records_empty():
    df = pd.DataFrame(columns=["StockCode"])

    result = filter_product_records(df)

    assert result.empty


def test_filter_product_records_missing_column():
    df = pd.DataFrame({
        "Quantity": [5, 10]
    })

    with pytest.raises(ValueError, match="StockCode"):
        filter_product_records(df)


def test_filter_product_records_no_mutation():
    df = pd.DataFrame({
        "StockCode": ["A01", " post ", "B02"],
        "Quantity": [5, 10, 15],
    })

    original_df = df.copy(deep=True)

    filter_product_records(df)

    pd.testing.assert_frame_equal(df, original_df)


@pytest.mark.parametrize(
    "function",
    [
        get_top_selling_products,
        get_top_revenue_products,
    ],
)
def test_product_rankings_exclude_non_products(function):
    df = pd.DataFrame({
        "StockCode": ["A01", "POST", "B02", "DOT"],
        "Description": [
            "Kalem",
            "Postage",
            "Defter",
            "Dotcom Postage",
        ],
        "Quantity": [5, 100, 10, 200],
        "Price": [10.0, 50.0, 20.0, 100.0],
    })

    result = function(df)

    assert result["StockCode"].tolist() == [
        "B02", "A01"
    ]


def test_non_product_filter_preserves_total_revenue():
    df = pd.DataFrame({
        "StockCode": ["A01", "POST"],
        "Description": ["Kalem", "Postage"],
        "Quantity": [5, 1],
        "Price": [10.0, 20.0],
    })

    products = get_top_revenue_products(df)

    assert products["Revenue"].sum() == 50.0
    assert calculate_total_revenue(df) == 70.0

def test_get_product_descriptions_first_valid():
    df = pd.DataFrame({
        "StockCode": ["A01", "A01", "A01", "B02"],
        "Description": [
            None,
            "Blue Mug",
            "Blue Ceramic Mug",
            "Red Mug",
        ],
    })

    result = get_product_descriptions(df)

    assert result["StockCode"].tolist() == ["A01", "B02"]
    assert result["Description"].tolist() == [
        "Blue Mug", "Red Mug"
    ]


def test_get_product_descriptions_blank_values():
    df = pd.DataFrame({
        "StockCode": ["A01", "A01", "A01"],
        "Description": ["", "   ", "  Blue Mug  "],
    })

    result = get_product_descriptions(df)

    assert result.loc[0, "Description"] == "Blue Mug"


def test_get_product_descriptions_all_missing():
    df = pd.DataFrame({
        "StockCode": ["A01", "A01"],
        "Description": [None, pd.NA],
    })

    result = get_product_descriptions(df)

    assert len(result) == 1
    assert pd.isna(result.loc[0, "Description"])


def test_get_product_descriptions_empty():
    df = pd.DataFrame(
        columns=["StockCode", "Description"]
    )

    result = get_product_descriptions(df)

    assert result.empty
    assert result.columns.tolist() == [
        "StockCode", "Description"
    ]


@pytest.mark.parametrize(
    "missing_column",
    ["StockCode", "Description"],
)
def test_get_product_descriptions_missing_column(
    missing_column
):
    df = pd.DataFrame({
        "StockCode": ["A01"],
        "Description": ["Blue Mug"],
    }).drop(columns=[missing_column])

    with pytest.raises(ValueError, match=missing_column):
        get_product_descriptions(df)


def test_get_product_descriptions_no_mutation():
    df = pd.DataFrame({
        "StockCode": ["A01", "A01"],
        "Description": ["  Blue Mug  ", None],
    })

    original_df = df.copy(deep=True)

    get_product_descriptions(df)

    pd.testing.assert_frame_equal(df, original_df)


def test_top_selling_products_same_stock_code():
    df = pd.DataFrame({
        "StockCode": ["A01", "A01", "A01", "B02"],
        "Description": [
            "Blue Mug",
            "Blue Ceramic Mug",
            None,
            "Red Mug",
        ],
        "Quantity": [10, 15, 5, 20],
    })

    result = get_top_selling_products(df)

    assert len(result) == 2
    assert result["StockCode"].tolist() == ["A01", "B02"]
    assert result["Quantity"].tolist() == [30, 20]
    assert result.loc[0, "Description"] == "Blue Mug"


def test_top_revenue_products_same_stock_code():
    df = pd.DataFrame({
        "StockCode": ["A01", "A01", "A01", "B02"],
        "Description": [
            "Blue Mug",
            "Blue Ceramic Mug",
            None,
            "Red Mug",
        ],
        "Quantity": [10, 15, 5, 20],
        "Price": [10.0, 20.0, 10.0, 15.0],
    })

    result = get_top_revenue_products(df)

    assert len(result) == 2
    assert result["StockCode"].tolist() == ["A01", "B02"]
    assert result["Revenue"].tolist() == [450.0, 300.0]


@pytest.mark.parametrize(
    "function",
    [
        get_top_selling_products,
        get_top_revenue_products,
    ],
)
def test_product_rankings_unique_stock_codes(function):
    df = pd.DataFrame({
        "StockCode": ["A01", "A01", "B02", "B02"],
        "Description": [
            "Blue Mug",
            "Blue Ceramic Mug",
            "Red Mug",
            "Red Ceramic Mug",
        ],
        "Quantity": [5, 10, 15, 20],
        "Price": [10.0, 20.0, 30.0, 40.0],
    })

    result = function(df)

    assert result["StockCode"].is_unique


def test_product_revenue_grouping_preserves_total():
    df = pd.DataFrame({
        "StockCode": ["A01", "A01", "B02", "POST"],
        "Description": [
            "Blue Mug",
            "Blue Ceramic Mug",
            "Red Mug",
            "Postage",
        ],
        "Quantity": [5, 10, 15, 1],
        "Price": [10.0, 20.0, 30.0, 50.0],
    })

    result = get_top_revenue_products(df)

    product_df = filter_product_records(df)

    assert result["Revenue"].sum() == pytest.approx(
        calculate_total_revenue(product_df)
    )

def test_monthly_revenue_default_rounding():
    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2009-12-01"
        ]),
        "Quantity": [1],
        "Price": [10.004],
    })

    result = calculate_monthly_revenue(df)

    assert result.loc[0, "Revenue"] == 10.00


def test_monthly_revenue_without_rounding():
    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2009-12-01"
        ]),
        "Quantity": [1],
        "Price": [10.004],
    })

    result = calculate_monthly_revenue(
        df,
        round_result=False
    )

    assert result.loc[0, "Revenue"] == pytest.approx(
        10.004
    )


def test_monthly_aov_without_early_rounding():
    df = pd.DataFrame({
        "Invoice": ["INV001", "INV002"],
        "InvoiceDate": pd.to_datetime([
            "2009-12-01",
            "2009-12-02",
        ]),
        "Quantity": [1, 1],
        "Price": [10.0055, 10.0055],
    })

    result = calculate_monthly_average_order_value(df)

    assert result.loc[0, "AOV"] == 10.01


def test_monthly_growth_without_early_rounding():
    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2009-12-01",
            "2010-01-01",
        ]),
        "Quantity": [1, 1],
        "Price": [10.004, 20.004],
    })

    result = calculate_monthly_revenue_growth(df)

    assert pd.isna(result.loc[0, "GrowthRate"])
    assert result.loc[1, "GrowthRate"] == 99.96


def test_monthly_growth_small_previous_revenue():
    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2009-12-01",
            "2010-01-01",
        ]),
        "Quantity": [1, 1],
        "Price": [0.004, 0.008],
    })

    result = calculate_monthly_revenue_growth(df)

    assert pd.isna(result.loc[0, "GrowthRate"])
    assert result.loc[1, "GrowthRate"] == 100.0


@pytest.mark.parametrize(
    "round_result",
    [True, False],
)
def test_monthly_revenue_precision_no_mutation(
    round_result
):
    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2009-12-01",
            "2010-01-01",
        ]),
        "Quantity": [2, 3],
        "Price": [10.004, 20.006],
    })

    original_df = df.copy(deep=True)

    calculate_monthly_revenue(
        df,
        round_result=round_result
    )

    pd.testing.assert_frame_equal(df, original_df)


def test_top_revenue_customers_default_rounding():
    df = pd.DataFrame({
        "Customer ID": [101, 102],
        "Quantity": [1, 1],
        "Price": [10.004, 20.006],
    })

    result = get_top_revenue_customers(df)

    assert result["Revenue"].tolist() == [
        20.01, 10.00
    ]


def test_top_revenue_customers_without_rounding():
    df = pd.DataFrame({
        "Customer ID": [101, 102],
        "Quantity": [1, 1],
        "Price": [10.004, 20.006],
    })

    result = get_top_revenue_customers(
        df,
        round_result=False
    )

    assert result["Revenue"].tolist() == pytest.approx(
        [20.006, 10.004]
    )


def test_top_customer_share_without_early_rounding():
    df = pd.DataFrame({
        "Customer ID": [101, 102],
        "Quantity": [1, 1],
        "Price": [10.004, 20.004],
    })

    result = calculate_top_customer_revenue_share(
        df,
        top_n=1
    )

    assert result == 66.66


def test_top_customer_share_small_revenue():
    df = pd.DataFrame({
        "Customer ID": [101, 102],
        "Quantity": [1, 1],
        "Price": [0.004, 0.008],
    })

    result = calculate_top_customer_revenue_share(
        df,
        top_n=1
    )

    assert result == 66.67


def test_top_customer_share_all_customers_precision():
    df = pd.DataFrame({
        "Customer ID": [101, 102, 103],
        "Quantity": [1, 1, 1],
        "Price": [10.004, 20.004, 30.004],
    })

    result = calculate_top_customer_revenue_share(
        df,
        top_n=10
    )

    assert result == 100.0


def test_top_customer_share_missing_customer_precision():
    df = pd.DataFrame({
        "Customer ID": [101, 102, None],
        "Quantity": [1, 1, 1],
        "Price": [10.004, 20.004, 30.004],
    })

    result = calculate_top_customer_revenue_share(
        df,
        top_n=10
    )

    assert result == 50.0


@pytest.mark.parametrize(
    "round_result",
    [True, False],
)
def test_top_revenue_customers_precision_no_mutation(
    round_result
):
    df = pd.DataFrame({
        "Customer ID": [101, 102],
        "Quantity": [2, 3],
        "Price": [10.004, 20.006],
    })

    original_df = df.copy(deep=True)

    get_top_revenue_customers(
        df,
        round_result=round_result
    )

    pd.testing.assert_frame_equal(df, original_df)

@pytest.mark.parametrize(
    "customer_ids, expected",
    [
        ([101, 102, 103, 104], 100.0),
        ([101, None, 103, None], 50.0),
        ([None, None, None], 0.0),
        ([101, 102, None], 66.67),
        ([101, None, None], 33.33),
        ([101, 101, 101, None], 75.0),
        ([101, pd.NA, float("nan")], 33.33),
        (["101", "102", None], 66.67),
    ],
)
def test_customer_data_coverage(
    customer_ids, expected
):
    df = pd.DataFrame({
        "Customer ID": customer_ids
    })

    result = calculate_customer_data_coverage(df)

    assert result == expected
    assert isinstance(result, float)


def test_customer_data_coverage_empty():
    df = pd.DataFrame(
        columns=["Customer ID"]
    )

    assert calculate_customer_data_coverage(df) == 0.0


def test_customer_data_coverage_missing_column():
    df = pd.DataFrame({
        "Quantity": [5, 10]
    })

    with pytest.raises(
        ValueError,
        match="Missing required column: Customer ID"
    ):
        calculate_customer_data_coverage(df)


def test_customer_data_coverage_no_mutation():
    df = pd.DataFrame({
        "Customer ID": [101, None, 102],
        "Quantity": [5, 10, 15],
    })

    original_df = df.copy(deep=True)

    calculate_customer_data_coverage(df)

    pd.testing.assert_frame_equal(df, original_df)

@pytest.mark.parametrize(
    "customer_ids, quantities, prices, expected",
    [
        (
            [101, 102],
            [1, 1],
            [100.0, 200.0],
            100.0
        ),
        (
            [101, 102, 103, None],
            [1, 1, 1, 1],
            [100.0, 200.0, 300.0, 400.0],
            60.0
        ),
        (
            [None, None],
            [1, 1],
            [100.0, 200.0],
            0.0
        ),
        (
            [101, None],
            [1, 1],
            [100.0, 200.0],
            33.33
        ),
        (
            [101, None],
            [2, 3],
            [100.0, 100.0],
            40.0
        ),
        (
            [101, 101, None],
            [1, 1, 1],
            [100.0, 200.0, 300.0],
            50.0
        ),
        (
            [101, pd.NA, float("nan")],
            [1, 1, 1],
            [100.0, 100.0, 100.0],
            33.33
        ),
        (
            ["101", "102", None],
            [1, 1, 1],
            [100.0, 100.0, 100.0],
            66.67
        ),
        (
            [101, None],
            [1, 1],
            [0.004, 0.008],
            33.33
        ),
        (
            [101, None],
            [0, 0],
            [100.0, 200.0],
            0.0
        ),
    ],
)
def test_customer_revenue_coverage(
    customer_ids,
    quantities,
    prices,
    expected
):
    df = pd.DataFrame({
        "Customer ID": customer_ids,
        "Quantity": quantities,
        "Price": prices,
    })

    result = calculate_customer_revenue_coverage(df)

    assert result == expected
    assert isinstance(result, float)


def test_customer_revenue_coverage_empty():
    df = pd.DataFrame(
        columns=[
            "Customer ID",
            "Quantity",
            "Price"
        ]
    )

    assert calculate_customer_revenue_coverage(df) == 0.0


@pytest.mark.parametrize(
    "missing_column",
    ["Customer ID", "Quantity", "Price"],
)
def test_customer_revenue_coverage_missing_column(
    missing_column
):
    df = pd.DataFrame({
        "Customer ID": [101, 102],
        "Quantity": [5, 10],
        "Price": [100.0, 200.0],
    }).drop(columns=[missing_column])

    with pytest.raises(
        ValueError,
        match=f"Missing required column: {missing_column}"
    ):
        calculate_customer_revenue_coverage(df)


def test_customer_revenue_coverage_no_mutation():
    df = pd.DataFrame({
        "Customer ID": [101, None, 102],
        "Quantity": [5, 10, 15],
        "Price": [10.0, 20.0, 30.0],
    })

    original_df = df.copy(deep=True)

    calculate_customer_revenue_coverage(df)

    pd.testing.assert_frame_equal(df, original_df)


def test_customer_revenue_coverage_consistency():
    df = pd.DataFrame({
        "Customer ID": [101, 102, 103, None],
        "Quantity": [1, 1, 1, 1],
        "Price": [100.0, 200.0, 300.0, 400.0],
    })

    coverage = calculate_customer_revenue_coverage(df)

    top_customer_share = (
        calculate_top_customer_revenue_share(
            df,
            top_n=10
        )
    )

    assert coverage == top_customer_share

def test_sales_summary_customer_coverage_values():
    df = pd.DataFrame({
        "Invoice": [
            "INV001", "INV002", "INV003", "INV004"
        ],
        "Customer ID": [101, 102, 103, None],
        "StockCode": ["A01", "B02", "C03", "D04"],
        "Description": [
            "Kalem", "Defter", "Silgi", "Kitap"
        ],
        "Quantity": [1, 1, 1, 1],
        "Price": [100.0, 200.0, 300.0, 400.0],
        "InvoiceDate": pd.to_datetime([
            "2009-12-01",
            "2009-12-02",
            "2009-12-03",
            "2009-12-04",
        ]),
    })

    summary = generate_sales_summary(df)

    assert summary["customer_data_coverage"] == 75.0
    assert summary["customer_revenue_coverage"] == 60.0


@pytest.mark.parametrize(
    "customer_ids, expected",
    [
        ([101, 102], 100.0),
        ([None, None], 0.0),
    ],
)
def test_sales_summary_customer_coverage_boundaries(
    customer_ids, expected
):
    df = pd.DataFrame({
        "Invoice": ["INV001", "INV002"],
        "Customer ID": customer_ids,
        "StockCode": ["A01", "B02"],
        "Description": ["Kalem", "Defter"],
        "Quantity": [1, 1],
        "Price": [100.0, 200.0],
        "InvoiceDate": pd.to_datetime([
            "2009-12-01",
            "2009-12-02",
        ]),
    })

    summary = generate_sales_summary(df)

    assert summary["customer_data_coverage"] == expected
    assert summary["customer_revenue_coverage"] == expected


def test_sales_summary_customer_coverage_empty():
    df = pd.DataFrame({
        "Invoice": pd.Series(dtype="string"),
        "Customer ID": pd.Series(dtype="string"),
        "StockCode": pd.Series(dtype="string"),
        "Description": pd.Series(dtype="string"),
        "Quantity": pd.Series(dtype="int64"),
        "Price": pd.Series(dtype="float64"),
        "InvoiceDate": pd.Series(dtype="datetime64[ns]"),
    })

    summary = generate_sales_summary(df)

    assert summary["customer_data_coverage"] == 0.0
    assert summary["customer_revenue_coverage"] == 0.0


def test_sales_summary_customer_coverage_json():
    df = pd.DataFrame({
        "Invoice": ["INV001", "INV002"],
        "Customer ID": [101, None],
        "StockCode": ["A01", "B02"],
        "Description": ["Kalem", "Defter"],
        "Quantity": [1, 1],
        "Price": [100.0, 300.0],
        "InvoiceDate": pd.to_datetime([
            "2009-12-01",
            "2010-01-01",
        ]),
    })

    summary = generate_sales_summary(df)

    json_data = json.dumps(
        summary,
        allow_nan=False
    )

    restored_summary = json.loads(json_data)

    assert restored_summary["customer_data_coverage"] == 50.0
    assert restored_summary["customer_revenue_coverage"] == 25.0


def test_sales_summary_customer_coverage_consistency():
    df = pd.DataFrame({
        "Invoice": ["INV001", "INV002", "INV003"],
        "Customer ID": [101, 102, None],
        "StockCode": ["A01", "B02", "C03"],
        "Description": ["Kalem", "Defter", "Silgi"],
        "Quantity": [2, 3, 5],
        "Price": [100.0, 200.0, 300.0],
        "InvoiceDate": pd.to_datetime([
            "2009-12-01",
            "2009-12-02",
            "2010-01-01",
        ]),
    })

    summary = generate_sales_summary(df)

    assert summary["customer_data_coverage"] == (
        calculate_customer_data_coverage(df)
    )

    assert summary["customer_revenue_coverage"] == (
        calculate_customer_revenue_coverage(df)
    )

    assert summary["top_customer_revenue_share"] <= (
        summary["customer_revenue_coverage"]
    )

@pytest.mark.parametrize(
    "dates, expected",
    [
        (
            ["2010-01-01", "2010-02-01", "2010-03-01"],
            []
        ),
        (
            ["2010-01-01", "2010-03-01"],
            ["2010-02"]
        ),
        (
            ["2010-01-01", "2010-05-01"],
            ["2010-02", "2010-03", "2010-04"]
        ),
        (
            ["2009-11-01", "2010-02-01"],
            ["2009-12", "2010-01"]
        ),
        (
            ["2010-01-01", "2010-01-15"],
            []
        ),
        (
            ["2010-04-01", "2010-01-01", "2010-02-01"],
            ["2010-03"]
        ),
        (
            ["2010-01-01", None, "2010-03-01"],
            ["2010-02"]
        ),
        (
            [None, None],
            []
        ),
        (
            ["2010-01-01"],
            []
        ),
        (
            ["2010-01-01", "2010-03-01", "2010-05-01"],
            ["2010-02", "2010-04"]
        ),
    ],
)
def test_detect_missing_months(dates, expected):
    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime(dates)
    })

    result = detect_missing_months(df)

    assert result == expected
    assert isinstance(result, list)


def test_detect_missing_months_empty():
    df = pd.DataFrame(
        columns=["InvoiceDate"]
    )

    assert detect_missing_months(df) == []


def test_detect_missing_months_missing_column():
    df = pd.DataFrame({
        "Quantity": [5, 10]
    })

    with pytest.raises(
        ValueError,
        match="Missing required column: InvoiceDate"
    ):
        detect_missing_months(df)


def test_detect_missing_months_invalid_date():
    df = pd.DataFrame({
        "InvoiceDate": [
            "2010-01-01",
            "invalid_date",
            "2010-03-01",
        ]
    })

    with pytest.raises(ValueError):
        detect_missing_months(df)


def test_detect_missing_months_no_mutation():
    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2010-03-01",
            "2010-01-01",
            None,
        ])
    })

    original_df = df.copy(deep=True)

    detect_missing_months(df)

    pd.testing.assert_frame_equal(df, original_df)


def test_detect_missing_months_json_compatibility():
    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2010-01-01",
            "2010-04-01",
        ])
    })

    result = detect_missing_months(df)

    restored = json.loads(
        json.dumps(result, allow_nan=False)
    )

    assert restored == ["2010-02", "2010-03"]

@pytest.mark.parametrize(
    "dates, observed, expected, missing, rate",
    [
        (
            ["2010-01-01", "2010-02-01", "2010-03-01"],
            3, 3, [], 100.0
        ),
        (
            ["2010-01-01", "2010-03-01"],
            2, 3, ["2010-02"], 66.67
        ),
        (
            ["2010-01-01", "2010-04-01"],
            2, 4, ["2010-02", "2010-03"], 50.0
        ),
        (
            ["2009-12-01", "2010-02-01"],
            2, 3, ["2010-01"], 66.67
        ),
        (
            ["2010-01-01", "2010-01-15"],
            1, 1, [], 100.0
        ),
        (
            ["2010-01-01"],
            1, 1, [], 100.0
        ),
        (
            ["2010-03-01", "2010-01-01", "2010-02-01"],
            3, 3, [], 100.0
        ),
        (
            ["2010-01-01", None, "2010-03-01"],
            2, 3, ["2010-02"], 66.67
        ),
        (
            ["2010-01-01", "2010-03-01", "2010-05-01"],
            3, 5, ["2010-02", "2010-04"], 60.0
        ),
        (
            ["2010-01-01", "2010-12-01"],
            2, 12,
            [
                "2010-02", "2010-03", "2010-04",
                "2010-05", "2010-06", "2010-07",
                "2010-08", "2010-09", "2010-10",
                "2010-11",
            ],
            16.67
        ),
    ],
)
def test_time_series_coverage(
    dates, observed, expected, missing, rate
):
    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime(dates)
    })

    result = calculate_time_series_coverage(df)

    assert result["observed_months"] == observed
    assert result["expected_months"] == expected
    assert result["missing_months"] == missing
    assert result["missing_month_count"] == len(missing)
    assert result["monthly_coverage_rate"] == rate


def test_time_series_coverage_date_range():
    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2010-03-25",
            "2010-01-05",
            "2010-02-15",
        ])
    })

    result = calculate_time_series_coverage(df)

    assert result["start_date"] == "2010-01-05"
    assert result["end_date"] == "2010-03-25"


@pytest.mark.parametrize(
    "dates",
    [[], [None, None]],
)
def test_time_series_coverage_no_valid_dates(dates):
    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime(dates)
    })

    result = calculate_time_series_coverage(df)

    assert result == {
        "start_date": None,
        "end_date": None,
        "observed_months": 0,
        "expected_months": 0,
        "missing_month_count": 0,
        "missing_months": [],
        "monthly_coverage_rate": 0.0,
        "partial_month_count": 0,
        "partial_months": []
    }


def test_time_series_coverage_missing_column():
    df = pd.DataFrame({
        "Quantity": [5, 10]
    })

    with pytest.raises(
        ValueError,
        match="Missing required column: InvoiceDate"
    ):
        calculate_time_series_coverage(df)


def test_time_series_coverage_invalid_date():
    df = pd.DataFrame({
        "InvoiceDate": [
            "2010-01-01",
            "invalid_date",
        ]
    })

    with pytest.raises(ValueError):
        calculate_time_series_coverage(df)


def test_time_series_coverage_no_mutation():
    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2010-03-01",
            "2010-01-01",
            None,
        ])
    })

    original_df = df.copy(deep=True)

    calculate_time_series_coverage(df)

    pd.testing.assert_frame_equal(df, original_df)


def test_time_series_coverage_json():
    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2010-01-01",
            "2010-03-01",
        ])
    })

    result = calculate_time_series_coverage(df)

    restored = json.loads(
        json.dumps(result, allow_nan=False)
    )

    assert restored == result


def test_time_series_coverage_consistency():
    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2010-01-01",
            "2010-03-01",
            "2010-05-01",
        ])
    })

    result = calculate_time_series_coverage(df)

    assert result["expected_months"] == (
        result["observed_months"]
        + result["missing_month_count"]
    )

    assert result["missing_months"] == (
        detect_missing_months(df)
    )

    assert 0 <= result["monthly_coverage_rate"] <= 100

@pytest.fixture
def time_series_sales_data():
    return pd.DataFrame({
        "Invoice": [
            "INV001", "INV002", "INV003"
        ],
        "Customer ID": [101, 102, 103],
        "StockCode": ["A01", "B02", "C03"],
        "Description": [
            "Kalem", "Defter", "Silgi"
        ],
        "Quantity": [5, 10, 15],
        "Price": [10.0, 20.0, 30.0],
        "InvoiceDate": pd.to_datetime([
            "2010-01-05",
            "2010-03-15",
            "2010-04-20",
        ]),
    })


def test_sales_summary_time_series_coverage(
    time_series_sales_data
):
    summary = generate_sales_summary(
        time_series_sales_data
    )

    assert summary["time_series_coverage"] == {
        "start_date": "2010-01-05",
        "end_date": "2010-04-20",
        "observed_months": 3,
        "expected_months": 4,
        "missing_month_count": 1,
        "missing_months": ["2010-02"],
        "monthly_coverage_rate": 75.0,
        "partial_month_count": 2,
        "partial_months": ["2010-01", "2010-04"]
    }


def test_sales_summary_time_series_coverage_json(
    time_series_sales_data
):
    summary = generate_sales_summary(
        time_series_sales_data
    )

    restored = json.loads(
        json.dumps(summary, allow_nan=False)
    )

    assert restored["time_series_coverage"] == (
        summary["time_series_coverage"]
    )


def test_sales_summary_time_series_coverage_empty(
    time_series_sales_data
):
    df = time_series_sales_data.iloc[0:0].copy()

    summary = generate_sales_summary(df)

    assert summary["time_series_coverage"] == {
        "start_date": None,
        "end_date": None,
        "observed_months": 0,
        "expected_months": 0,
        "missing_month_count": 0,
        "missing_months": [],
        "monthly_coverage_rate": 0.0,
        "partial_month_count": 0,
        "partial_months": []
    }


def test_sales_summary_time_series_coverage_consistency(
    time_series_sales_data
):
    summary = generate_sales_summary(
        time_series_sales_data
    )

    coverage = summary["time_series_coverage"]

    assert coverage == calculate_time_series_coverage(
        time_series_sales_data
    )

    assert coverage["observed_months"] == len(
        summary["monthly_revenue"]
    )

    assert coverage["observed_months"] == len(
        summary["monthly_orders"]
    )

    assert coverage["observed_months"] == len(
        summary["monthly_units_sold"]
    )


def test_sales_summary_growth_with_missing_month(
    time_series_sales_data
):
    summary = generate_sales_summary(
        time_series_sales_data
    )

    growth = summary["monthly_revenue_growth"]

    assert growth == [
        {
            "Month": "2010-01",
            "GrowthRate": None,
            "GrowthStatus": "no_previous_month",
            "IsComparable": False
        },
        {
            "Month": "2010-03",
            "GrowthRate": None,
            "GrowthStatus": "missing_previous_month",
            "IsComparable": False
        },
        {
            "Month": "2010-04",
            "GrowthRate": 125.0,
            "GrowthStatus": "partial_period",
            "IsComparable": False
        }
    ]


def test_sales_summary_time_series_no_mutation(
    time_series_sales_data
):
    original_df = time_series_sales_data.copy(
        deep=True
    )

    generate_sales_summary(time_series_sales_data)

    pd.testing.assert_frame_equal(
        time_series_sales_data,
        original_df
    )

@pytest.mark.parametrize(
    "dates, expected",
    [
        (
            ["2010-01-01", "2010-03-31"],
            []
        ),
        (
            ["2010-01-05", "2010-03-31"],
            ["2010-01"]
        ),
        (
            ["2010-01-01", "2010-03-15"],
            ["2010-03"]
        ),
        (
            ["2010-01-05", "2010-03-15"],
            ["2010-01", "2010-03"]
        ),
        (
            ["2010-01-05", "2010-01-15"],
            ["2010-01"]
        ),
        (
            ["2010-01-01", "2010-01-31"],
            []
        ),
        (
            ["2010-01-01"],
            ["2010-01"]
        ),
        (
            ["2010-01-31"],
            ["2010-01"]
        ),
        (
            ["2009-12-01", "2010-12-09"],
            ["2010-12"]
        ),
        (
            ["2010-03-15", "2010-01-05"],
            ["2010-01", "2010-03"]
        ),
        (
            ["2010-01-01", None, "2010-03-15"],
            ["2010-03"]
        ),
        (
            ["2012-02-01", "2012-02-29"],
            []
        ),
        (
            ["2010-02-01", "2010-02-28"],
            []
        ),
        (
            ["2012-02-01", "2012-02-28"],
            ["2012-02"]
        ),
    ],
)
def test_detect_partial_boundary_months(
    dates, expected
):
    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime(dates)
    })

    result = detect_partial_boundary_months(df)

    assert result == expected
    assert isinstance(result, list)


@pytest.mark.parametrize(
    "dates",
    [[], [None, None]],
)
def test_partial_boundary_months_no_valid_dates(
    dates
):
    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime(dates)
    })

    assert detect_partial_boundary_months(df) == []


def test_partial_boundary_months_missing_column():
    df = pd.DataFrame({
        "Quantity": [5, 10]
    })

    with pytest.raises(
        ValueError,
        match="Missing required column: InvoiceDate"
    ):
        detect_partial_boundary_months(df)


def test_partial_boundary_months_invalid_date():
    df = pd.DataFrame({
        "InvoiceDate": [
            "2010-01-01",
            "invalid_date",
        ]
    })

    with pytest.raises(ValueError):
        detect_partial_boundary_months(df)


def test_partial_boundary_months_no_mutation():
    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2010-03-15",
            "2010-01-05",
            None,
        ])
    })

    original_df = df.copy(deep=True)

    detect_partial_boundary_months(df)

    pd.testing.assert_frame_equal(df, original_df)


def test_partial_boundary_months_json():
    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2010-01-05",
            "2010-03-15",
        ])
    })

    result = detect_partial_boundary_months(df)

    restored = json.loads(
        json.dumps(result, allow_nan=False)
    )

    assert restored == ["2010-01", "2010-03"]
@pytest.mark.parametrize(
    "dates, expected",
    [
        (["2010-01-01", "2010-03-31"], []),
        (["2010-01-05", "2010-03-31"], ["2010-01"]),
        (["2010-01-01", "2010-03-15"], ["2010-03"]),
        (["2010-01-05", "2010-03-15"], ["2010-01", "2010-03"]),
        (["2010-01-05", "2010-01-15"], ["2010-01"]),
        (["2009-12-01", "2010-12-09"], ["2010-12"])
    ]
)
def test_time_series_partial_month_coverage(dates, expected):
    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime(dates)
    })

    coverage = calculate_time_series_coverage(df)

    assert coverage["partial_months"] == expected
    assert coverage["partial_month_count"] == len(expected)

    assert isinstance(coverage["partial_month_count"], int)
    assert isinstance(coverage["partial_months"], list)


def test_time_series_partial_missing_consistency():
    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2010-01-05",
            "2010-03-15"
        ])
    })

    coverage = calculate_time_series_coverage(df)

    assert coverage["missing_months"] == ["2010-02"]
    assert coverage["partial_months"] == ["2010-01", "2010-03"]

    assert set(coverage["missing_months"]).isdisjoint(
        coverage["partial_months"]
    )


def test_sales_summary_partial_months(time_series_sales_data):
    summary = generate_sales_summary(time_series_sales_data)

    coverage = summary["time_series_coverage"]

    assert coverage["partial_month_count"] == 2
    assert coverage["partial_months"] == ["2010-01", "2010-04"]


def test_sales_summary_partial_months_json(time_series_sales_data):
    summary = generate_sales_summary(time_series_sales_data)

    serialized = json.dumps(summary, allow_nan=False)
    restored = json.loads(serialized)

    coverage = restored["time_series_coverage"]

    assert coverage["partial_month_count"] == 2
    assert coverage["partial_months"] == ["2010-01", "2010-04"]

@pytest.mark.parametrize(
    "dates, prices, expected",
    [
        (
            ["2010-01-01", "2010-02-28"],
            [100.0, 200.0],
            ["no_previous_month", "comparable"]
        ),
        (
            ["2010-01-01", "2010-02-15"],
            [100.0, 200.0],
            ["no_previous_month", "partial_period"]
        ),
        (
            ["2010-01-05", "2010-02-28"],
            [100.0, 200.0],
            ["no_previous_month", "partial_period"]
        ),
        (
            ["2010-01-05", "2010-02-15"],
            [100.0, 200.0],
            ["no_previous_month", "partial_period"]
        ),
        (
            ["2010-01-01", "2010-03-31"],
            [100.0, 200.0],
            ["no_previous_month", "missing_previous_month"]
        ),
        (
            ["2010-01-01", "2010-02-28"],
            [0.0, 200.0],
            ["no_previous_month", "zero_previous_revenue"]
        ),
        (
            ["2010-01-15"],
            [100.0],
            ["no_previous_month"]
        ),
        (
            ["2009-12-01", "2010-01-31"],
            [100.0, 200.0],
            ["no_previous_month", "comparable"]
        ),
        (
            ["2012-01-01", "2012-02-29"],
            [100.0, 200.0],
            ["no_previous_month", "comparable"]
        ),
        (
            ["2010-01-05", "2010-02-15", "2010-03-31"],
            [100.0, 200.0, 300.0],
            ["no_previous_month", "partial_period", "comparable"]
        ),
        (
            ["2010-01-01", "2010-02-28"],
            [100.0, 100.0],
            ["no_previous_month", "comparable"]
        ),
        (
            ["2010-01-05", "2010-03-15"],
            [100.0, 200.0],
            ["no_previous_month", "missing_previous_month"]
        ),
        (
            ["2010-01-05", "2010-02-15"],
            [0.0, 200.0],
            ["no_previous_month", "zero_previous_revenue"]
        )
    ]
)
def test_monthly_growth_reliability_status(
    dates,
    prices,
    expected
):
    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime(dates),
        "Quantity": [1] * len(dates),
        "Price": prices
    })

    result = calculate_monthly_growth_reliability(df)

    assert result["GrowthStatus"].tolist() == expected

    assert result["IsComparable"].tolist() == [
        status == "comparable"
        for status in expected
    ]

def test_monthly_growth_reliability_preserves_growth():
    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2010-01-01",
            "2010-02-15"
        ]),
        "Quantity": [1, 1],
        "Price": [100.0, 200.0]
    })

    original = calculate_monthly_revenue_growth(df)

    result = calculate_monthly_growth_reliability(df)

    pd.testing.assert_frame_equal(
        result[["Month", "GrowthRate"]],
        original
    )

    assert result.iloc[1]["GrowthRate"] == 100.0
    assert result.iloc[1]["GrowthStatus"] == "partial_period"
    assert not result.iloc[1]["IsComparable"]

def test_monthly_growth_reliability_empty():
    df = pd.DataFrame({
        "InvoiceDate": pd.Series(dtype="datetime64[ns]"),
        "Quantity": pd.Series(dtype="int64"),
        "Price": pd.Series(dtype="float64")
    })

    result = calculate_monthly_growth_reliability(df)

    assert result.empty

    assert result.columns.tolist() == [
        "Month",
        "GrowthRate",
        "GrowthStatus",
        "IsComparable"
    ]
def test_monthly_growth_reliability_missing_dates():
    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2010-01-01",
            None,
            "2010-02-28"
        ]),
        "Quantity": [1, 1, 1],
        "Price": [100.0, 500.0, 200.0]
    })

    result = calculate_monthly_growth_reliability(df)

    assert len(result) == 2

    assert result["GrowthStatus"].tolist() == [
        "no_previous_month",
        "comparable"
    ]

    assert result.iloc[1]["GrowthRate"] == 100.0

@pytest.mark.parametrize(
    "missing_column",
    ["InvoiceDate", "Quantity", "Price"]
)
def test_monthly_growth_reliability_missing_column(
    missing_column
):
    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime(["2010-01-01"]),
        "Quantity": [1],
        "Price": [100.0]
    })

    df = df.drop(columns=[missing_column])

    with pytest.raises(ValueError, match=missing_column):
        calculate_monthly_growth_reliability(df)

def test_monthly_growth_reliability_no_mutation():
    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2010-01-01",
            "2010-02-15"
        ]),
        "Quantity": [1, 2],
        "Price": [100.0, 200.0]
    })

    original = df.copy(deep=True)

    calculate_monthly_growth_reliability(df)

    pd.testing.assert_frame_equal(df, original)

def test_monthly_growth_reliability_schema():
    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2010-01-01",
            "2010-02-28"
        ]),
        "Quantity": [1, 1],
        "Price": [100.0, 200.0]
    })

    result = calculate_monthly_growth_reliability(df)

    assert result.columns.tolist() == [
        "Month",
        "GrowthRate",
        "GrowthStatus",
        "IsComparable"
    ]

    assert pd.api.types.is_bool_dtype(
        result["IsComparable"]
    )

    assert pd.api.types.is_numeric_dtype(
        result["GrowthRate"]
    )

    assert all(
        isinstance(status, str)
        for status in result["GrowthStatus"]
    )

def test_monthly_growth_reliability_missing_dates():
    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2010-01-01",
            None,
            "2010-02-28"
        ]),
        "Quantity": [1, 1, 1],
        "Price": [100.0, 500.0, 200.0]
    })

    result = calculate_monthly_growth_reliability(df)

    assert len(result) == 2

    assert result["GrowthStatus"].tolist() == [
        "no_previous_month",
        "comparable"
    ]

    assert result.iloc[1]["GrowthRate"] == 100.0

def test_monthly_growth_reliability_unsorted_dates():
    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2010-02-28",
            "2010-01-01"
        ]),
        "Quantity": [1, 1],
        "Price": [200.0, 100.0]
    })

    result = calculate_monthly_growth_reliability(df)

    assert result["Month"].astype(str).tolist() == [
        "2010-01",
        "2010-02"
    ]

    assert result["GrowthStatus"].tolist() == [
        "no_previous_month",
        "comparable"
    ]

def test_sales_summary_growth_reliability_schema(
    time_series_sales_data
):
    summary = generate_sales_summary(time_series_sales_data)

    expected_keys = {
        "Month",
        "GrowthRate",
        "GrowthStatus",
        "IsComparable"
    }

    for record in summary["monthly_revenue_growth"]:
        assert set(record.keys()) == expected_keys

        assert isinstance(record["Month"], str)
        assert isinstance(record["GrowthStatus"], str)
        assert isinstance(record["IsComparable"], bool)

        assert (
            record["GrowthRate"] is None
            or isinstance(record["GrowthRate"], (int, float))
        )

def test_sales_summary_growth_reliability_consistency(
    time_series_sales_data
):
    summary = generate_sales_summary(time_series_sales_data)

    valid_statuses = {
        "no_previous_month",
        "missing_previous_month",
        "zero_previous_revenue",
        "partial_period",
        "comparable"
    }

    for record in summary["monthly_revenue_growth"]:
        assert record["GrowthStatus"] in valid_statuses

        assert record["IsComparable"] == (
            record["GrowthStatus"] == "comparable"
        )

        if record["IsComparable"]:
            assert record["GrowthRate"] is not None

def test_sales_summary_growth_partial_coverage_consistency(
    time_series_sales_data
):
    summary = generate_sales_summary(time_series_sales_data)

    partial_months = set(
        summary["time_series_coverage"]["partial_months"]
    )

    growth = summary["monthly_revenue_growth"]

    for index, record in enumerate(growth):
        current_month = record["Month"]

        previous_month = (
            growth[index - 1]["Month"]
            if index > 0
            else None
        )

        if (
            current_month in partial_months
            or previous_month in partial_months
        ):
            assert record["IsComparable"] is False

def test_sales_summary_growth_reliability_empty(
    time_series_sales_data
):
    df = time_series_sales_data.iloc[0:0].copy()

    summary = generate_sales_summary(df)

    assert summary["monthly_revenue_growth"] == []

def test_sales_summary_growth_reliability_function_consistency(
    time_series_sales_data
):
    result = calculate_monthly_growth_reliability(
        time_series_sales_data
    )

    result["Month"] = result["Month"].astype(str)

    expected = dataframe_to_records(result)

    summary = generate_sales_summary(time_series_sales_data)

    assert summary["monthly_revenue_growth"] == expected

def test_sales_summary_growth_reliability_json_types(
    time_series_sales_data
):
    summary = generate_sales_summary(time_series_sales_data)

    serialized = json.dumps(summary, allow_nan=False)

    restored = json.loads(serialized)

    growth = restored["monthly_revenue_growth"]

    assert growth[0]["GrowthRate"] is None
    assert growth[0]["IsComparable"] is False

    assert growth[1]["GrowthStatus"] == "missing_previous_month"
    assert growth[1]["GrowthRate"] is None

    assert growth[2]["GrowthRate"] == 125.0
    assert growth[2]["GrowthStatus"] == "partial_period"
    assert growth[2]["IsComparable"] is False

    assert restored == summary

@pytest.mark.parametrize("top_n", [1, 2, 10])
def test_product_rankings_consistency(top_n):

    df = pd.DataFrame({
        "StockCode": ["A01", "A01", "B02", "C03", "POST"],
        "Description": [
            "Kalem", "Kalem Yeni", "Defter",
            "Silgi", "Postage"
        ],
        "Quantity": [5, 3, 2, 4, 100],
        "Price": [10.0, 10.0, 100.0, 5.0, 100.0]
    })

    result = calculate_product_rankings(df, top_n=top_n)

    pd.testing.assert_frame_equal(
        result["top_selling_products"],
        get_top_selling_products(df, top_n=top_n)
    )

    pd.testing.assert_frame_equal(
        result["top_revenue_products"],
        get_top_revenue_products(df, top_n=top_n)
    )

@pytest.mark.parametrize(
    "top_n",
    [0, -1, 1.5, "10", True]
)
def test_product_rankings_invalid_top_n(top_n):

    df = pd.DataFrame({
        "StockCode": ["A01"],
        "Description": ["Kalem"],
        "Quantity": [5],
        "Price": [10.0]
    })

    with pytest.raises(ValueError, match="top_n"):
        calculate_product_rankings(df, top_n=top_n)

@pytest.mark.parametrize(
    "missing_column",
    ["StockCode", "Description", "Quantity", "Price"]
)
def test_product_rankings_missing_column(missing_column):

    df = pd.DataFrame({
        "StockCode": ["A01"],
        "Description": ["Kalem"],
        "Quantity": [5],
        "Price": [10.0]
    })

    df = df.drop(columns=[missing_column])

    with pytest.raises(ValueError, match=missing_column):
        calculate_product_rankings(df)

def test_product_rankings_no_mutation():

    df = pd.DataFrame({
        "StockCode": ["A01", "POST"],
        "Description": ["Kalem", "Postage"],
        "Quantity": [5, 10],
        "Price": [10.0, 20.0]
    })

    original_df = df.copy(deep=True)

    calculate_product_rankings(df)

    pd.testing.assert_frame_equal(df, original_df)

def test_product_rankings_empty():

    df = pd.DataFrame({
        "StockCode": pd.Series(dtype="string"),
        "Description": pd.Series(dtype="string"),
        "Quantity": pd.Series(dtype="int64"),
        "Price": pd.Series(dtype="float64")
    })

    result = calculate_product_rankings(df)

    assert result["top_selling_products"].empty
    assert result["top_revenue_products"].empty

    assert result["top_selling_products"].columns.tolist() == [
        "StockCode", "Description", "Quantity"
    ]

    assert result["top_revenue_products"].columns.tolist() == [
        "StockCode", "Description", "Revenue"
    ]

def test_product_rankings_revenue_precision():

    df = pd.DataFrame({
        "StockCode": ["A01", "B02"],
        "Description": ["Kalem", "Defter"],
        "Quantity": [1, 1],
        "Price": [10.001, 10.004]
    })

    result = calculate_product_rankings(df, top_n=1)

    top_revenue = result["top_revenue_products"]

    assert top_revenue.iloc[0]["StockCode"] == "B02"
    assert top_revenue.iloc[0]["Revenue"] == 10.0

@pytest.mark.parametrize("top_n", [1, 2, 10])
def test_product_rankings_equal_values(top_n):

    df = pd.DataFrame({
        "StockCode": ["C03", "A01", "B02"],
        "Description": ["Silgi", "Kalem", "Defter"],
        "Quantity": [5, 5, 5],
        "Price": [10.0, 10.0, 10.0]
    })

    result = calculate_product_rankings(
        df, top_n=top_n
    )

    pd.testing.assert_frame_equal(
        result["top_selling_products"],
        get_top_selling_products(df, top_n=top_n)
    )

    pd.testing.assert_frame_equal(
        result["top_revenue_products"],
        get_top_revenue_products(df, top_n=top_n)
    )

def test_product_rankings_only_non_products():

    df = pd.DataFrame({
        "StockCode": [
            "POST", "DOT", "M",
            "BANK CHARGES", "D", "C2"
        ],
        "Description": [
            "Postage", "Dotcom Postage",
            "Manual", "Bank Charges",
            "Discount", "Carriage"
        ],
        "Quantity": [1, 2, 3, 4, 5, 6],
        "Price": [10.0] * 6
    })

    result = calculate_product_rankings(df)

    assert result["top_selling_products"].empty
    assert result["top_revenue_products"].empty

    pd.testing.assert_frame_equal(
        result["top_selling_products"],
        get_top_selling_products(df)
    )

    pd.testing.assert_frame_equal(
        result["top_revenue_products"],
        get_top_revenue_products(df)
    )

def test_product_rankings_normalized_exclusions():

    df = pd.DataFrame({
        "StockCode": [
            "A01", " post ", "dot",
            " M ", "", "   ", None
        ],
        "Description": [
            "Kalem", "Postage", "Dotcom",
            "Manual", "Empty", "Blank", "Missing"
        ],
        "Quantity": [5, 100, 100, 100, 100, 100, 100],
        "Price": [10.0] * 7
    })

    result = calculate_product_rankings(df)

    assert result[
        "top_selling_products"
    ]["StockCode"].tolist() == ["A01"]

    assert result[
        "top_revenue_products"
    ]["StockCode"].tolist() == ["A01"]

    assert result[
        "top_selling_products"
    ].iloc[0]["Quantity"] == 5

    assert result[
        "top_revenue_products"
    ].iloc[0]["Revenue"] == 50.0

@pytest.mark.parametrize(
    "missing_description",
    [None, "", "   ", pd.NA]
)
def test_product_rankings_missing_description(
    missing_description
):

    df = pd.DataFrame({
        "StockCode": ["A01", "A01", "B02"],
        "Description": [
            missing_description,
            "Kalem",
            "Defter"
        ],
        "Quantity": [5, 3, 2],
        "Price": [10.0, 10.0, 20.0]
    })

    result = calculate_product_rankings(df)

    for ranking in result.values():

        product = ranking.loc[
            ranking["StockCode"] == "A01"
        ].iloc[0]

        assert product["Description"] == "Kalem"

def test_product_rankings_all_descriptions_missing():

    df = pd.DataFrame({
        "StockCode": ["A01", "A01"],
        "Description": [None, ""],
        "Quantity": [5, 3],
        "Price": [10.0, 10.0]
    })

    result = calculate_product_rankings(df)

    selling = result["top_selling_products"]
    revenue = result["top_revenue_products"]

    assert len(selling) == 1
    assert len(revenue) == 1

    assert pd.isna(selling.iloc[0]["Description"])
    assert pd.isna(revenue.iloc[0]["Description"])

    assert selling.iloc[0]["Quantity"] == 8
    assert revenue.iloc[0]["Revenue"] == 80.0

def test_product_rankings_json_serializable():

    df = pd.DataFrame({
        "StockCode": ["A01", "B02"],
        "Description": ["Kalem", None],
        "Quantity": [5, 2],
        "Price": [10.0, 30.0]
    })

    result = calculate_product_rankings(df)

    records = {
        key: dataframe_to_records(value)
        for key, value in result.items()
    }

    serialized = json.dumps(
        records,
        allow_nan=False
    )

    restored = json.loads(serialized)

    assert restored == records

    assert restored[
        "top_selling_products"
    ][0]["Quantity"] == 5

    assert restored[
        "top_revenue_products"
    ][0]["Revenue"] == 60.0

    assert restored[
        "top_revenue_products"
    ][0]["Description"] is None

def test_sales_summary_product_rankings_consistency(
    time_series_sales_data
):
    df = time_series_sales_data

    summary = generate_sales_summary(df)

    expected_selling = dataframe_to_records(
        get_top_selling_products(df)
    )

    expected_revenue = dataframe_to_records(
        get_top_revenue_products(df)
    )

    assert (
        summary["top_selling_products"]
        == expected_selling
    )

    assert (
        summary["top_revenue_products"]
        == expected_revenue
    )

def test_sales_summary_top_selling_products_schema(
    time_series_sales_data
):
    summary = generate_sales_summary(
        time_series_sales_data
    )

    expected_keys = {
        "StockCode",
        "Description",
        "Quantity"
    }

    records = summary["top_selling_products"]

    assert len(records) > 0

    for record in records:
        assert set(record.keys()) == expected_keys

        assert isinstance(
            record["Quantity"], (int, float)
        )

def test_sales_summary_top_selling_products_values(
    time_series_sales_data
):
    summary = generate_sales_summary(
        time_series_sales_data
    )

    products = summary["top_selling_products"]

    assert [
        record["StockCode"]
        for record in products
    ] == ["C03", "B02", "A01"]

    assert [
        record["Quantity"]
        for record in products
    ] == [15, 10, 5]

def test_sales_summary_product_rankings_empty(
    time_series_sales_data
):
    df = time_series_sales_data.iloc[0:0].copy()

    summary = generate_sales_summary(df)

    assert summary["top_selling_products"] == []
    assert summary["top_revenue_products"] == []

def test_sales_summary_product_rankings_json(
    time_series_sales_data
):
    summary = generate_sales_summary(
        time_series_sales_data
    )

    serialized = json.dumps(
        summary,
        allow_nan=False
    )

    restored = json.loads(serialized)

    assert (
        restored["top_selling_products"]
        == summary["top_selling_products"]
    )

    assert (
        restored["top_revenue_products"]
        == summary["top_revenue_products"]
    )

    assert restored == summary

def test_sales_summary_product_preparation_called_once(
    time_series_sales_data,
    monkeypatch
):
    import backend.analytics as analytics

    original_filter = analytics.filter_product_records

    call_count = 0

    def tracked_filter(df):
        nonlocal call_count

        call_count += 1

        return original_filter(df)

    monkeypatch.setattr(
        analytics,
        "filter_product_records",
        tracked_filter
    )

    analytics.generate_sales_summary(
        time_series_sales_data
    )

    assert call_count == 1

@pytest.mark.parametrize(
    "top_n",
    [1, 2, 10, 100]
)
def test_customer_metrics_matches_existing_functions(
    time_series_sales_data,
    top_n
):
    import backend.analytics as analytics

    df = time_series_sales_data.copy()

    result = calculate_customer_metrics(
        df,
        top_n=top_n
    )

    expected_functions = {
        "total_customers":
            analytics.calculate_total_customers,

        "average_orders_per_customer":
            analytics.calculate_average_orders_per_customer,

        "repeat_customers":
            analytics.calculate_repeat_customers,

        "repeat_customer_rate":
            analytics.calculate_repeat_customer_rate,

        "average_revenue_per_customer":
            analytics.calculate_average_revenue_per_customer,

        "average_units_per_customer":
            analytics.calculate_average_units_per_customer,

        "single_purchase_customers":
            analytics.calculate_single_purchase_customers,

        "single_purchase_customer_rate":
            analytics.calculate_single_purchase_customer_rate,

        "customer_data_coverage":
            analytics.calculate_customer_data_coverage,

        "customer_revenue_coverage":
            analytics.calculate_customer_revenue_coverage
    }

    for key, function in expected_functions.items():
        assert result[key] == function(df)

    assert result["top_customer_revenue_share"] == (
        analytics.calculate_top_customer_revenue_share(
            df,
            top_n=top_n
        )
    )

    pd.testing.assert_frame_equal(
        result["top_revenue_customers"],
        analytics.get_top_revenue_customers(
            df,
            top_n=top_n
        )
    )

def test_customer_metrics_multiple_orders():

    df = pd.DataFrame({
        "Customer ID": [101, 101, 101, 102, None],
        "Invoice": ["A", "A", "B", "C", "D"],
        "Quantity": [2, 3, 1, 4, 5],
        "Price": [50.0] * 5
    })

    result = calculate_customer_metrics(df)

    assert result["total_customers"] == 2
    assert result["repeat_customers"] == 1
    assert result["repeat_customer_rate"] == 50.0
    assert result["single_purchase_customers"] == 1
    assert result["single_purchase_customer_rate"] == 50.0
    assert result["average_orders_per_customer"] == 1.5
    assert result["average_revenue_per_customer"] == 250.0
    assert result["average_units_per_customer"] == 5.0
    assert result["customer_data_coverage"] == 80.0
    assert result["customer_revenue_coverage"] == 66.67
    assert result["top_customer_revenue_share"] == 66.67

    assert result["top_revenue_customers"][
        "Revenue"
    ].tolist() == [300.0, 200.0]

@pytest.mark.parametrize(
    "customer_ids",
    [[], [None, None]]
)
def test_customer_metrics_no_known_customers(
    customer_ids
):
    size = len(customer_ids)

    df = pd.DataFrame({
        "Customer ID": customer_ids,
        "Invoice": ["INV001"] * size,
        "Quantity": [2] * size,
        "Price": [10.0] * size
    })

    result = calculate_customer_metrics(df)

    for key, value in result.items():

        if key == "top_revenue_customers":
            assert value.empty

            assert list(value.columns) == [
                "Customer ID",
                "Revenue"
            ]
        else:
            assert value == 0

@pytest.mark.parametrize(
    "missing_column",
    [
        "Customer ID",
        "Invoice",
        "Quantity",
        "Price"
    ]
)
def test_customer_metrics_missing_column(
    time_series_sales_data,
    missing_column
):
    df = time_series_sales_data.drop(
        columns=[missing_column]
    )

    with pytest.raises(
        ValueError,
        match=missing_column
    ):
        calculate_customer_metrics(df)

@pytest.mark.parametrize(
    "top_n",
    [0, -1, 1.5, "10", True, None]
)
def test_customer_metrics_invalid_top_n(
    time_series_sales_data,
    top_n
):
    with pytest.raises(
        ValueError,
        match="top_n"
    ):
        calculate_customer_metrics(
            time_series_sales_data,
            top_n=top_n
        )

def test_customer_metrics_revenue_precision():

    df = pd.DataFrame({
        "Customer ID": [101, 102],
        "Invoice": ["A", "B"],
        "Quantity": [1, 1],
        "Price": [10.004, 20.004]
    })

    result = calculate_customer_metrics(
        df,
        top_n=1
    )

    assert result["top_customer_revenue_share"] == 66.66

    assert result["top_revenue_customers"][
        "Revenue"
    ].tolist() == [20.0]

def test_customer_metrics_no_mutation(
    time_series_sales_data
):
    df = time_series_sales_data.copy(deep=True)

    original_df = df.copy(deep=True)

    calculate_customer_metrics(df)

    pd.testing.assert_frame_equal(
        df,
        original_df
    )

def test_sales_summary_shared_customer_metrics(
    time_series_sales_data
):
    df = time_series_sales_data.copy()

    expected = calculate_customer_metrics(df)

    summary = generate_sales_summary(df)

    for key, value in expected.items():

        if key == "top_revenue_customers":
            continue

        assert summary[key] == value

def test_sales_summary_shared_customer_rankings(
    time_series_sales_data
):
    import backend.analytics as analytics

    df = time_series_sales_data.copy()

    expected = analytics.dataframe_to_records(
        analytics.get_top_revenue_customers(df)
    )

    summary = generate_sales_summary(df)

    assert summary["top_revenue_customers"] == expected

def test_sales_summary_customer_metrics_called_once(
    time_series_sales_data,
    monkeypatch
):
    import backend.analytics as analytics

    original_function = (
        analytics.calculate_customer_metrics
    )

    call_count = 0

    def tracked_function(*args, **kwargs):
        nonlocal call_count

        call_count += 1

        return original_function(
            *args,
            **kwargs
        )

    monkeypatch.setattr(
        analytics,
        "calculate_customer_metrics",
        tracked_function
    )

    analytics.generate_sales_summary(
        time_series_sales_data
    )

    assert call_count == 1

def test_sales_summary_no_redundant_customer_calls(
    time_series_sales_data,
    monkeypatch
):
    import backend.analytics as analytics

    def unexpected_call(*args, **kwargs):
        pytest.fail(
            "Redundant customer calculation detected"
        )

    legacy_functions = [
        "calculate_total_customers",
        "calculate_average_orders_per_customer",
        "calculate_repeat_customers",
        "calculate_repeat_customer_rate",
        "calculate_average_revenue_per_customer",
        "get_top_revenue_customers",
        "calculate_top_customer_revenue_share",
        "calculate_average_units_per_customer",
        "calculate_single_purchase_customers",
        "calculate_single_purchase_customer_rate",
        "calculate_customer_data_coverage",
        "calculate_customer_revenue_coverage"
    ]

    for function_name in legacy_functions:

        monkeypatch.setattr(
            analytics,
            function_name,
            unexpected_call
        )

    analytics.generate_sales_summary(
        time_series_sales_data
    )

def test_sales_summary_shared_customer_metrics_json(
    time_series_sales_data
):
    summary = generate_sales_summary(
        time_series_sales_data
    )

    restored = json.loads(
        json.dumps(
            summary,
            allow_nan=False
        )
    )

    assert restored["total_customers"] == 3

    assert restored["repeat_customers"] == 0

    assert restored["single_purchase_customers"] == 3

    assert restored["customer_data_coverage"] == 100.0

    assert restored["customer_revenue_coverage"] == 100.0

    assert len(
        restored["top_revenue_customers"]
    ) == 3

@pytest.mark.parametrize(
    "metric_name, function_name",
    [
        (
            "monthly_revenue",
            "calculate_monthly_revenue"
        ),
        (
            "monthly_orders",
            "calculate_monthly_orders"
        ),
        (
            "monthly_units_sold",
            "calculate_monthly_units_sold"
        ),
        (
            "monthly_aov",
            "calculate_monthly_average_order_value"
        ),
        (
            "monthly_revenue_growth",
            "calculate_monthly_growth_reliability"
        )
    ]
)
def test_monthly_metrics_consistency(
    time_series_sales_data,
    metric_name,
    function_name
):
    import backend.analytics as analytics

    df = time_series_sales_data.copy()

    result = calculate_monthly_metrics(df)

    expected = getattr(
        analytics,
        function_name
    )(df)

    pd.testing.assert_frame_equal(
        result[metric_name],
        expected
    )

@pytest.mark.parametrize(
    "missing_column",
    [
        "InvoiceDate",
        "Invoice",
        "Quantity",
        "Price"
    ]
)
def test_monthly_metrics_missing_column(
    time_series_sales_data,
    missing_column
):
    df = time_series_sales_data.drop(
        columns=[missing_column]
    )

    with pytest.raises(
        ValueError,
        match=missing_column
    ):
        calculate_monthly_metrics(df)

def test_monthly_metrics_empty(
    time_series_sales_data
):
    df = time_series_sales_data.iloc[0:0].copy()

    result = calculate_monthly_metrics(df)

    expected_columns = {
        "monthly_revenue": ["Month", "Revenue"],
        "monthly_orders": ["Month", "Orders"],
        "monthly_units_sold": ["Month", "Units"],
        "monthly_aov": ["Month", "AOV"],
        "monthly_revenue_growth": [
            "Month",
            "GrowthRate",
            "GrowthStatus",
            "IsComparable"
        ]
    }

    assert set(result.keys()) == set(
        expected_columns.keys()
    )

    for key, columns in expected_columns.items():

        assert result[key].empty

        assert result[key].columns.tolist() == columns

def test_monthly_metrics_invalid_date(
    time_series_sales_data
):
    df = time_series_sales_data.copy()

    df["InvoiceDate"] = [
        "2010-01-05",
        "invalid-date",
        "2010-04-20"
    ]

    with pytest.raises(ValueError):
        calculate_monthly_metrics(df)

def test_monthly_metrics_all_dates_missing(
    time_series_sales_data
):
    df = time_series_sales_data.copy()

    df["InvoiceDate"] = pd.NaT

    result = calculate_monthly_metrics(df)

    for value in result.values():
        assert value.empty

def test_monthly_metrics_growth_precision():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2010-01-01",
            "2010-02-28"
        ]),
        "Invoice": ["A", "B"],
        "Quantity": [1, 1],
        "Price": [10.004, 20.004]
    })

    result = calculate_monthly_metrics(df)

    assert result["monthly_revenue"][
        "Revenue"
    ].tolist() == [10.0, 20.0]

    growth = result["monthly_revenue_growth"]

    assert growth.iloc[1]["GrowthRate"] == 99.96

    assert growth.iloc[1]["GrowthStatus"] == (
        "comparable"
    )

def test_monthly_metrics_zero_previous_revenue():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2010-01-01",
            "2010-02-28"
        ]),
        "Invoice": ["A", "B"],
        "Quantity": [1, 1],
        "Price": [0.0, 100.0]
    })

    result = calculate_monthly_metrics(df)

    growth = result["monthly_revenue_growth"]

    assert pd.isna(
        growth.iloc[1]["GrowthRate"]
    )

    assert growth.iloc[1]["GrowthStatus"] == (
        "zero_previous_revenue"
    )

    assert not growth.iloc[1]["IsComparable"]

def test_monthly_metrics_no_mutation(
    time_series_sales_data
):
    df = time_series_sales_data.copy(deep=True)

    original_df = df.copy(deep=True)

    calculate_monthly_metrics(df)

    pd.testing.assert_frame_equal(
        df,
        original_df
    )

def test_monthly_metrics_missing_month():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2010-01-01",
            "2010-03-31"
        ]),
        "Invoice": ["A", "B"],
        "Quantity": [10, 20],
        "Price": [10.0, 10.0]
    })

    result = calculate_monthly_metrics(df)

    growth = result["monthly_revenue_growth"]

    assert growth["Month"].astype(str).tolist() == [
        "2010-01", "2010-03"
    ]

    assert growth["GrowthRate"].isna().all()

    assert growth.iloc[1]["GrowthStatus"] == (
        "missing_previous_month"
    )

    assert not growth.iloc[1]["IsComparable"]

@pytest.mark.parametrize(
    "dates, expected_status, expected_comparable",
    [
        (
            ["2010-01-01", "2010-02-28"],
            "comparable",
            True
        ),
        (
            ["2010-01-05", "2010-02-28"],
            "partial_period",
            False
        ),
        (
            ["2010-01-01", "2010-02-15"],
            "partial_period",
            False
        ),
        (
            ["2010-01-05", "2010-02-15"],
            "partial_period",
            False
        )
    ]
)
def test_monthly_metrics_partial_period(
    dates,
    expected_status,
    expected_comparable
):

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime(dates),
        "Invoice": ["A", "B"],
        "Quantity": [10, 20],
        "Price": [10.0, 10.0]
    })

    result = calculate_monthly_metrics(df)

    growth = result["monthly_revenue_growth"]

    assert growth.iloc[1]["GrowthRate"] == 100.0

    assert growth.iloc[1]["GrowthStatus"] == (
        expected_status
    )

    assert bool(
        growth.iloc[1]["IsComparable"]
    ) == expected_comparable

def test_monthly_metrics_year_transition():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2009-12-01",
            "2010-01-31"
        ]),
        "Invoice": ["A", "B"],
        "Quantity": [10, 15],
        "Price": [10.0, 10.0]
    })

    result = calculate_monthly_metrics(df)

    growth = result["monthly_revenue_growth"]

    assert growth["Month"].astype(str).tolist() == [
        "2009-12", "2010-01"
    ]

    assert growth.iloc[1]["GrowthRate"] == 50.0

    assert growth.iloc[1]["GrowthStatus"] == (
        "comparable"
    )

    assert growth.iloc[1]["IsComparable"]

def test_monthly_metrics_unsorted_dates(
    time_series_sales_data
):

    df = time_series_sales_data.copy()

    shuffled_df = df.iloc[::-1].reset_index(
        drop=True
    )

    expected = calculate_monthly_metrics(df)

    result = calculate_monthly_metrics(
        shuffled_df
    )

    for key in expected:

        pd.testing.assert_frame_equal(
            result[key],
            expected[key]
        )

def test_monthly_metrics_missing_dates():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2010-01-01",
            None,
            "2010-02-28"
        ]),
        "Invoice": ["A", "B", "C"],
        "Quantity": [10, 100, 20],
        "Price": [10.0, 10.0, 10.0]
    })

    result = calculate_monthly_metrics(df)

    assert result["monthly_revenue"][
        "Revenue"
    ].tolist() == [100.0, 200.0]

    assert result["monthly_orders"][
        "Orders"
    ].tolist() == [1, 1]

    assert result["monthly_units_sold"][
        "Units"
    ].tolist() == [10, 20]

    assert result["monthly_aov"][
        "AOV"
    ].tolist() == [100.0, 200.0]

def test_monthly_metrics_unique_orders():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2010-01-01",
            "2010-01-01",
            "2010-01-31"
        ]),
        "Invoice": ["A", "A", "B"],
        "Quantity": [2, 3, 5],
        "Price": [10.0, 10.0, 20.0]
    })

    result = calculate_monthly_metrics(df)

    assert result["monthly_revenue"].iloc[0][
        "Revenue"
    ] == 150.0

    assert result["monthly_orders"].iloc[0][
        "Orders"
    ] == 2

    assert result["monthly_units_sold"].iloc[0][
        "Units"
    ] == 10

    assert result["monthly_aov"].iloc[0][
        "AOV"
    ] == 75.0

def test_monthly_metrics_aov_precision():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2010-01-01",
            "2010-01-31"
        ]),
        "Invoice": ["A", "B"],
        "Quantity": [1, 1],
        "Price": [0.0055, 0.0055]
    })

    result = calculate_monthly_metrics(df)

    assert result["monthly_revenue"].iloc[0][
        "Revenue"
    ] == 0.01

    assert result["monthly_aov"].iloc[0][
        "AOV"
    ] == 0.01

def test_monthly_metrics_zero_orders():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2010-01-01",
            "2010-01-31"
        ]),
        "Invoice": [None, None],
        "Quantity": [5, 10],
        "Price": [10.0, 10.0]
    })

    result = calculate_monthly_metrics(df)

    assert result["monthly_orders"].iloc[0][
        "Orders"
    ] == 0

    assert result["monthly_revenue"].iloc[0][
        "Revenue"
    ] == 150.0

    assert result["monthly_aov"].iloc[0][
        "AOV"
    ] == 0.0

@pytest.mark.parametrize(
    "metric_name, function_name",
    [
        (
            "monthly_revenue",
            "calculate_monthly_revenue"
        ),
        (
            "monthly_orders",
            "calculate_monthly_orders"
        ),
        (
            "monthly_units_sold",
            "calculate_monthly_units_sold"
        ),
        (
            "monthly_aov",
            "calculate_monthly_average_order_value"
        ),
        (
            "monthly_revenue_growth",
            "calculate_monthly_growth_reliability"
        )
    ]
)
def test_sales_summary_shared_monthly_metrics(
    time_series_sales_data,
    metric_name,
    function_name
):
    import backend.analytics as analytics

    df = time_series_sales_data.copy()

    expected = getattr(
        analytics,
        function_name
    )(df)

    expected["Month"] = (
        expected["Month"].astype(str)
    )

    summary = generate_sales_summary(df)

    assert summary[metric_name] == (
        analytics.dataframe_to_records(expected)
    )

def test_sales_summary_monthly_metrics_called_once(
    time_series_sales_data,
    monkeypatch
):
    import backend.analytics as analytics

    original_function = (
        analytics.calculate_monthly_metrics
    )

    call_count = 0

    def tracked_function(*args, **kwargs):

        nonlocal call_count

        call_count += 1

        return original_function(
            *args,
            **kwargs
        )

    monkeypatch.setattr(
        analytics,
        "calculate_monthly_metrics",
        tracked_function
    )

    analytics.generate_sales_summary(
        time_series_sales_data
    )

    assert call_count == 1

def test_sales_summary_no_redundant_monthly_calls(
    time_series_sales_data,
    monkeypatch
):
    import backend.analytics as analytics

    def unexpected_call(*args, **kwargs):

        pytest.fail(
            "Redundant monthly calculation detected"
        )

    legacy_functions = [
        "calculate_monthly_revenue",
        "calculate_monthly_orders",
        "calculate_monthly_units_sold",
        "calculate_monthly_average_order_value",
        "calculate_monthly_revenue_growth",
        "calculate_monthly_growth_reliability"
    ]

    for function_name in legacy_functions:

        monkeypatch.setattr(
            analytics,
            function_name,
            unexpected_call
        )

    analytics.generate_sales_summary(
        time_series_sales_data
    )

def test_sales_summary_shared_monthly_metrics_json(
    time_series_sales_data
):
    summary = generate_sales_summary(
        time_series_sales_data
    )

    restored = json.loads(
        json.dumps(
            summary,
            allow_nan=False
        )
    )

    monthly_keys = [
        "monthly_revenue",
        "monthly_orders",
        "monthly_units_sold",
        "monthly_aov",
        "monthly_revenue_growth"
    ]

    for key in monthly_keys:

        assert isinstance(
            restored[key],
            list
        )

        for record in restored[key]:

            assert isinstance(
                record["Month"],
                str
            )

    assert restored["monthly_revenue_growth"][0][
        "GrowthRate"
    ] is None

def test_sales_summary_shared_monthly_metrics_empty(
    time_series_sales_data
):
    df = time_series_sales_data.iloc[0:0].copy()

    summary = generate_sales_summary(df)

    monthly_keys = [
        "monthly_revenue",
        "monthly_orders",
        "monthly_units_sold",
        "monthly_aov",
        "monthly_revenue_growth"
    ]

    for key in monthly_keys:

        assert summary[key] == []

def test_sales_summary_daily_metrics_preserved(
    time_series_sales_data
):
    import backend.analytics as analytics

    df = time_series_sales_data.copy()

    expected_revenue = (
        analytics.calculate_daily_revenue(df)
    )

    expected_orders = (
        analytics.calculate_daily_orders(df)
    )

    expected_revenue["Date"] = (
        expected_revenue["Date"]
        .dt.strftime("%Y-%m-%d")
    )

    expected_orders["Date"] = (
        expected_orders["Date"]
        .dt.strftime("%Y-%m-%d")
    )

    summary = generate_sales_summary(df)

    assert summary["daily_revenue"] == (
        analytics.dataframe_to_records(
            expected_revenue
        )
    )

    assert summary["daily_orders"] == (
        analytics.dataframe_to_records(
            expected_orders
        )
    )

def test_monthly_metrics_precomputed_partial_months(
    time_series_sales_data
):
    import backend.analytics as analytics

    df = time_series_sales_data.copy()

    partial_months = (
        analytics.detect_partial_boundary_months(df)
    )

    expected = calculate_monthly_metrics(df)

    result = calculate_monthly_metrics(
        df,
        partial_months=partial_months
    )

    for key in expected:

        pd.testing.assert_frame_equal(
            result[key],
            expected[key]
        )

@pytest.mark.parametrize(
    "partial_months",
    [
        [],
        ["2010-01", "2010-04"]
    ]
)
def test_monthly_metrics_no_redundant_partial_detection(
    time_series_sales_data,
    monkeypatch,
    partial_months
):
    import backend.analytics as analytics

    def unexpected_call(*args, **kwargs):

        pytest.fail(
            "Redundant partial month detection"
        )

    monkeypatch.setattr(
        analytics,
        "detect_partial_boundary_months",
        unexpected_call
    )

    analytics.calculate_monthly_metrics(
        time_series_sales_data,
        partial_months=partial_months
    )

def test_monthly_metrics_default_partial_detection(
    time_series_sales_data,
    monkeypatch
):
    import backend.analytics as analytics

    original_function = (
        analytics.detect_partial_boundary_months
    )

    call_count = 0

    def tracked_function(*args, **kwargs):

        nonlocal call_count

        call_count += 1

        return original_function(
            *args,
            **kwargs
        )

    monkeypatch.setattr(
        analytics,
        "detect_partial_boundary_months",
        tracked_function
    )

    analytics.calculate_monthly_metrics(
        time_series_sales_data
    )

    assert call_count == 1

def test_sales_summary_no_redundant_partial_detection(
    time_series_sales_data,
    monkeypatch
):
    import backend.analytics as analytics

    def unexpected_call(*args, **kwargs):

        pytest.fail(
            "Redundant partial month detection"
        )

    monkeypatch.setattr(
        analytics,
        "detect_partial_boundary_months",
        unexpected_call
    )

    analytics.generate_sales_summary(
        time_series_sales_data
    )

def test_monthly_metrics_partial_months_no_mutation(
    time_series_sales_data
):
    partial_months = [
        "2010-01",
        "2010-04"
    ]

    original_months = partial_months.copy()

    calculate_monthly_metrics(
        time_series_sales_data,
        partial_months=partial_months
    )

    assert partial_months == original_months

def test_sales_summary_shared_partial_months_consistency(
    time_series_sales_data
):
    import backend.analytics as analytics

    df = time_series_sales_data.copy()

    expected_coverage = (
        analytics.calculate_time_series_coverage(df)
    )

    expected_growth = (
        analytics.calculate_monthly_growth_reliability(df)
    )

    expected_growth["Month"] = (
        expected_growth["Month"].astype(str)
    )

    summary = generate_sales_summary(df)

    assert summary["time_series_coverage"] == (
        expected_coverage
    )

    assert summary["monthly_revenue_growth"] == (
        analytics.dataframe_to_records(
            expected_growth
        )
    )

@pytest.mark.parametrize(
    "metric_name, function_name",
    [
        (
            "daily_revenue",
            "calculate_daily_revenue"
        ),
        (
            "daily_orders",
            "calculate_daily_orders"
        )
    ]
)
def test_daily_metrics_consistency(
    time_series_sales_data,
    metric_name,
    function_name
):
    import backend.analytics as analytics

    df = time_series_sales_data.copy()

    result = calculate_daily_metrics(df)

    expected = getattr(
        analytics,
        function_name
    )(df)

    pd.testing.assert_frame_equal(
        result[metric_name],
        expected
    )

@pytest.mark.parametrize(
    "metric_name, function_name",
    [
        (
            "daily_revenue",
            "calculate_daily_revenue"
        ),
        (
            "daily_orders",
            "calculate_daily_orders"
        )
    ]
)
def test_daily_metrics_consistency(
    time_series_sales_data,
    metric_name,
    function_name
):
    import backend.analytics as analytics

    df = time_series_sales_data.copy()

    result = calculate_daily_metrics(df)

    expected = getattr(
        analytics,
        function_name
    )(df)

    pd.testing.assert_frame_equal(
        result[metric_name],
        expected
    )

def test_daily_metrics_multiple_transactions():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2010-01-05 08:30:00",
            "2010-01-05 14:45:00",
            "2010-01-05 19:20:00",
            "2010-01-06 10:00:00"
        ]),
        "Invoice": ["A", "A", "B", "C"],
        "Quantity": [2, 3, 5, 4],
        "Price": [10.0, 10.0, 20.0, 50.0]
    })

    result = calculate_daily_metrics(df)

    revenue = result["daily_revenue"]
    orders = result["daily_orders"]

    assert revenue["Date"].dt.strftime(
        "%Y-%m-%d"
    ).tolist() == [
        "2010-01-05",
        "2010-01-06"
    ]

    assert revenue["Revenue"].tolist() == [
        150.0,
        200.0
    ]

    assert orders["Orders"].tolist() == [
        2,
        1
    ]

@pytest.mark.parametrize(
    "missing_column",
    [
        "InvoiceDate",
        "Invoice",
        "Quantity",
        "Price"
    ]
)
def test_daily_metrics_missing_column(
    time_series_sales_data,
    missing_column
):
    df = time_series_sales_data.drop(
        columns=[missing_column]
    )

    with pytest.raises(
        ValueError,
        match=missing_column
    ):
        calculate_daily_metrics(df)

def test_daily_metrics_empty(
    time_series_sales_data
):
    df = time_series_sales_data.iloc[0:0].copy()

    result = calculate_daily_metrics(df)

    assert set(result.keys()) == {
        "daily_revenue",
        "daily_orders"
    }

    assert result["daily_revenue"].empty

    assert result["daily_orders"].empty

    assert result["daily_revenue"].columns.tolist() == [
        "Date",
        "Revenue"
    ]

    assert result["daily_orders"].columns.tolist() == [
        "Date",
        "Orders"
    ]

def test_daily_metrics_invalid_date(
    time_series_sales_data
):
    df = time_series_sales_data.copy()

    df["InvoiceDate"] = [
        "2010-01-05",
        "invalid-date",
        "2010-04-20"
    ]

    with pytest.raises(ValueError):
        calculate_daily_metrics(df)

def test_daily_metrics_missing_dates():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2010-01-05",
            None,
            "2010-01-06"
        ]),
        "Invoice": ["A", "B", "C"],
        "Quantity": [10, 100, 20],
        "Price": [10.0, 10.0, 10.0]
    })

    result = calculate_daily_metrics(df)

    assert result["daily_revenue"][
        "Revenue"
    ].tolist() == [100.0, 200.0]

    assert result["daily_orders"][
        "Orders"
    ].tolist() == [1, 1]


def test_daily_metrics_all_dates_missing(
    time_series_sales_data
):
    df = time_series_sales_data.copy()

    df["InvoiceDate"] = pd.NaT

    result = calculate_daily_metrics(df)

    assert result["daily_revenue"].empty

    assert result["daily_orders"].empty

def test_daily_metrics_unsorted_dates(
    time_series_sales_data
):
    df = time_series_sales_data.copy()

    shuffled_df = df.iloc[::-1].reset_index(
        drop=True
    )

    expected = calculate_daily_metrics(df)

    result = calculate_daily_metrics(
        shuffled_df
    )

    for key in expected:

        pd.testing.assert_frame_equal(
            result[key],
            expected[key]
        )

def test_daily_metrics_revenue_precision():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2010-01-05",
            "2010-01-05"
        ]),
        "Invoice": ["A", "B"],
        "Quantity": [1, 1],
        "Price": [10.004, 20.004]
    })

    result = calculate_daily_metrics(df)

    assert result["daily_revenue"].iloc[0][
        "Revenue"
    ] == 30.01

    assert result["daily_orders"].iloc[0][
        "Orders"
    ] == 2

def test_daily_metrics_missing_invoice():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2010-01-05",
            "2010-01-05"
        ]),
        "Invoice": ["A", None],
        "Quantity": [5, 10],
        "Price": [10.0, 10.0]
    })

    result = calculate_daily_metrics(df)

    assert result["daily_revenue"].iloc[0][
        "Revenue"
    ] == 150.0

    assert result["daily_orders"].iloc[0][
        "Orders"
    ] == 1

def test_daily_metrics_no_mutation(
    time_series_sales_data
):
    df = time_series_sales_data.copy(deep=True)

    original_df = df.copy(deep=True)

    calculate_daily_metrics(df)

    pd.testing.assert_frame_equal(
        df,
        original_df
    )

@pytest.mark.parametrize(
    "metric_name, function_name",
    [
        (
            "daily_revenue",
            "calculate_daily_revenue"
        ),
        (
            "daily_orders",
            "calculate_daily_orders"
        )
    ]
)
def test_sales_summary_shared_daily_metrics(
    time_series_sales_data,
    metric_name,
    function_name
):
    import backend.analytics as analytics

    df = time_series_sales_data.copy()

    expected = getattr(
        analytics,
        function_name
    )(df)

    expected["Date"] = (
        expected["Date"].dt.strftime("%Y-%m-%d")
    )

    summary = generate_sales_summary(df)

    assert summary[metric_name] == (
        analytics.dataframe_to_records(expected)
    )

def test_sales_summary_daily_metrics_called_once(
    time_series_sales_data,
    monkeypatch
):
    import backend.analytics as analytics

    original_function = (
        analytics.calculate_daily_metrics
    )

    call_count = 0

    def tracked_function(*args, **kwargs):

        nonlocal call_count

        call_count += 1

        return original_function(
            *args,
            **kwargs
        )

    monkeypatch.setattr(
        analytics,
        "calculate_daily_metrics",
        tracked_function
    )

    analytics.generate_sales_summary(
        time_series_sales_data
    )

    assert call_count == 1

def test_sales_summary_no_redundant_daily_calls(
    time_series_sales_data,
    monkeypatch
):
    import backend.analytics as analytics

    def unexpected_call(*args, **kwargs):

        pytest.fail(
            "Redundant daily calculation detected"
        )

    legacy_functions = [
        "calculate_daily_revenue",
        "calculate_daily_orders"
    ]

    for function_name in legacy_functions:

        monkeypatch.setattr(
            analytics,
            function_name,
            unexpected_call
        )

    analytics.generate_sales_summary(
        time_series_sales_data
    )

def test_sales_summary_shared_daily_metrics_json(
    time_series_sales_data
):
    summary = generate_sales_summary(
        time_series_sales_data
    )

    restored = json.loads(
        json.dumps(
            summary,
            allow_nan=False
        )
    )

    for key in ["daily_revenue", "daily_orders"]:

        assert isinstance(
            restored[key],
            list
        )

        for record in restored[key]:

            assert isinstance(
                record["Date"],
                str
            )

            assert len(record["Date"]) == 10

    assert restored["daily_revenue"] == (
        summary["daily_revenue"]
    )

    assert restored["daily_orders"] == (
        summary["daily_orders"]
    )

def test_sales_summary_shared_daily_metrics_empty(
    time_series_sales_data
):
    df = time_series_sales_data.iloc[0:0].copy()

    summary = generate_sales_summary(df)

    assert summary["daily_revenue"] == []

    assert summary["daily_orders"] == []

def test_daily_metrics_independent_results(
    time_series_sales_data
):
    result = calculate_daily_metrics(
        time_series_sales_data
    )

    original_orders = (
        result["daily_orders"].copy(deep=True)
    )

    result["daily_revenue"].loc[0, "Date"] = (
        pd.Timestamp("2020-01-01")
    )

    result["daily_revenue"].loc[0, "Revenue"] = (
        99999.0
    )

    pd.testing.assert_frame_equal(
        result["daily_orders"],
        original_orders
    )

def test_daily_metrics_invoice_across_days():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2010-01-05",
            "2010-01-05",
            "2010-01-06"
        ]),
        "Invoice": ["A", "A", "A"],
        "Quantity": [2, 3, 5],
        "Price": [10.0, 10.0, 10.0]
    })

    result = calculate_daily_metrics(df)

    assert result["daily_orders"][
        "Orders"
    ].tolist() == [1, 1]

    assert result["daily_revenue"][
        "Revenue"
    ].tolist() == [50.0, 50.0]

@pytest.mark.parametrize(
    "metric_name, function_name",
    [
        (
            "total_revenue",
            "calculate_total_revenue"
        ),
        (
            "total_orders",
            "calculate_total_orders"
        ),
        (
            "total_units_sold",
            "calculate_total_units_sold"
        ),
        (
            "average_order_value",
            "calculate_average_order_value"
        ),
        (
            "average_items_per_order",
            "calculate_average_items_per_order"
        )
    ]
)
def test_sales_metrics_consistency(
    time_series_sales_data,
    metric_name,
    function_name
):
    import backend.analytics as analytics

    df = time_series_sales_data.copy()

    result = calculate_sales_metrics(df)

    expected = getattr(
        analytics,
        function_name
    )(df)

    assert result[metric_name] == expected

def test_sales_metrics_values():

    df = pd.DataFrame({
        "Invoice": ["A", "A", "B"],
        "Quantity": [2, 3, 5],
        "Price": [10.0, 10.0, 20.0]
    })

    result = calculate_sales_metrics(df)

    assert result == {
        "total_revenue": 150.0,
        "total_orders": 2,
        "total_units_sold": 10,
        "average_order_value": 75.0,
        "average_items_per_order": 5.0
    }

@pytest.mark.parametrize(
    "missing_column",
    [
        "Invoice",
        "Quantity",
        "Price"
    ]
)
def test_sales_metrics_missing_column(
    time_series_sales_data,
    missing_column
):
    df = time_series_sales_data.drop(
        columns=[missing_column]
    )

    with pytest.raises(
        ValueError,
        match=missing_column
    ):
        calculate_sales_metrics(df)

def test_sales_metrics_empty(
    time_series_sales_data
):
    df = time_series_sales_data.iloc[0:0].copy()

    result = calculate_sales_metrics(df)

    assert result == {
        "total_revenue": 0.0,
        "total_orders": 0,
        "total_units_sold": 0,
        "average_order_value": 0.0,
        "average_items_per_order": 0.0
    }

def test_sales_metrics_zero_orders():

    df = pd.DataFrame({
        "Invoice": [None, None],
        "Quantity": [5, 10],
        "Price": [10.0, 10.0]
    })

    result = calculate_sales_metrics(df)

    assert result["total_revenue"] == 150.0

    assert result["total_orders"] == 0

    assert result["total_units_sold"] == 15

    assert result["average_order_value"] == 0.0

    assert result["average_items_per_order"] == 0.0

def test_sales_metrics_precision():

    df = pd.DataFrame({
        "Invoice": ["A", "B", "C"],
        "Quantity": [1, 1, 2],
        "Price": [10.004, 10.004, 10.004]
    })

    result = calculate_sales_metrics(df)

    assert result["total_revenue"] == pytest.approx(
        40.016
    )

    assert result["average_order_value"] == pytest.approx(
        40.016 / 3
    )

    assert result["average_items_per_order"] == 1.33

def test_sales_metrics_no_mutation(
    time_series_sales_data
):
    df = time_series_sales_data.copy(deep=True)

    original_df = df.copy(deep=True)

    calculate_sales_metrics(df)

    pd.testing.assert_frame_equal(
        df,
        original_df
    )

@pytest.mark.parametrize(
    "function_name",
    [
        "calculate_total_revenue",
        "calculate_total_orders",
        "calculate_total_units_sold"
    ]
)
def test_sales_metrics_calculation_called_once(
    time_series_sales_data,
    monkeypatch,
    function_name
):
    import backend.analytics as analytics

    original_function = getattr(
        analytics,
        function_name
    )

    call_count = 0

    def tracked_function(*args, **kwargs):

        nonlocal call_count

        call_count += 1

        return original_function(
            *args,
            **kwargs
        )

    monkeypatch.setattr(
        analytics,
        function_name,
        tracked_function
    )

    analytics.calculate_sales_metrics(
        time_series_sales_data
    )

    assert call_count == 1

def test_sales_metrics_json(
    time_series_sales_data
):
    result = calculate_sales_metrics(
        time_series_sales_data
    )

    restored = json.loads(
        json.dumps(
            result,
            allow_nan=False
        )
    )

    assert restored == result

    assert isinstance(
        restored["total_orders"],
        int
    )

    assert isinstance(
        restored["total_units_sold"],
        int
    )

    assert isinstance(
        restored["total_revenue"],
        float
    )

@pytest.mark.parametrize(
    "metric_name, function_name",
    [
        (
            "total_revenue",
            "calculate_total_revenue"
        ),
        (
            "total_orders",
            "calculate_total_orders"
        ),
        (
            "total_units_sold",
            "calculate_total_units_sold"
        ),
        (
            "average_order_value",
            "calculate_average_order_value"
        ),
        (
            "average_items_per_order",
            "calculate_average_items_per_order"
        )
    ]
)
def test_sales_summary_shared_sales_metrics(
    time_series_sales_data,
    metric_name,
    function_name
):
    import backend.analytics as analytics

    df = time_series_sales_data.copy()

    expected = getattr(
        analytics,
        function_name
    )(df)

    if metric_name in [
        "total_revenue",
        "average_order_value"
    ]:
        expected = round(float(expected), 2)

    summary = generate_sales_summary(df)

    assert summary[metric_name] == expected

@pytest.mark.parametrize(
    "function_name",
    [
        "calculate_sales_metrics",
        "calculate_total_revenue",
        "calculate_total_orders",
        "calculate_total_units_sold"
    ]
)
def test_sales_summary_core_calculation_called_once(
    time_series_sales_data,
    monkeypatch,
    function_name
):
    import backend.analytics as analytics

    original_function = getattr(
        analytics,
        function_name
    )

    call_count = 0

    def tracked_function(*args, **kwargs):

        nonlocal call_count

        call_count += 1

        return original_function(
            *args,
            **kwargs
        )

    monkeypatch.setattr(
        analytics,
        function_name,
        tracked_function
    )

    analytics.generate_sales_summary(
        time_series_sales_data
    )

    assert call_count == 1

def test_sales_summary_no_redundant_average_calls(
    time_series_sales_data,
    monkeypatch
):
    import backend.analytics as analytics

    def unexpected_call(*args, **kwargs):

        pytest.fail(
            "Redundant average calculation detected"
        )

    for function_name in [
        "calculate_average_order_value",
        "calculate_average_items_per_order"
    ]:

        monkeypatch.setattr(
            analytics,
            function_name,
            unexpected_call
        )

    analytics.generate_sales_summary(
        time_series_sales_data
    )

def test_customer_metrics_precomputed_revenue(
    time_series_sales_data
):
    import backend.analytics as analytics

    df = time_series_sales_data.copy()

    total_revenue = (
        analytics.calculate_total_revenue(df)
    )

    expected = analytics.calculate_customer_metrics(df)

    result = analytics.calculate_customer_metrics(
        df,
        total_revenue=total_revenue
    )

    assert result.keys() == expected.keys()

    for key in expected:

        if isinstance(expected[key], pd.DataFrame):

            pd.testing.assert_frame_equal(
                result[key],
                expected[key]
            )

        else:

            assert result[key] == expected[key]

@pytest.mark.parametrize(
    "total_revenue",
    [0.0, 700.0]
)
def test_customer_metrics_no_redundant_revenue(
    time_series_sales_data,
    monkeypatch,
    total_revenue
):
    import backend.analytics as analytics

    def unexpected_call(*args, **kwargs):

        pytest.fail(
            "Redundant total revenue calculation"
        )

    monkeypatch.setattr(
        analytics,
        "calculate_total_revenue",
        unexpected_call
    )

    result = analytics.calculate_customer_metrics(
        time_series_sales_data,
        total_revenue=total_revenue
    )

    if total_revenue == 0.0:

        assert result[
            "customer_revenue_coverage"
        ] == 0.0

        assert result[
            "top_customer_revenue_share"
        ] == 0.0

    else:

        assert result[
            "customer_revenue_coverage"
        ] == 100.0

        assert result[
            "top_customer_revenue_share"
        ] == 100.0

def test_customer_metrics_default_revenue_calculation(
    time_series_sales_data,
    monkeypatch
):
    import backend.analytics as analytics

    original_function = (
        analytics.calculate_total_revenue
    )

    call_count = 0

    def tracked_function(*args, **kwargs):

        nonlocal call_count

        call_count += 1

        return original_function(
            *args,
            **kwargs
        )

    monkeypatch.setattr(
        analytics,
        "calculate_total_revenue",
        tracked_function
    )

    analytics.calculate_customer_metrics(
        time_series_sales_data
    )

    assert call_count == 1

def test_sales_summary_shared_revenue_precision(
    time_series_sales_data
):
    df = time_series_sales_data.iloc[:2].copy()

    df["Quantity"] = [1, 1]

    df["Price"] = [10.004, 20.004]

    df["Customer ID"] = [101, None]

    summary = generate_sales_summary(df)

    assert summary["total_revenue"] == 30.01

    expected_coverage = round(
        10.004 / 30.008 * 100,
        2
    )

    assert summary[
        "customer_revenue_coverage"
    ] == expected_coverage

    assert summary[
        "top_customer_revenue_share"
    ] == expected_coverage

@pytest.mark.parametrize(
    "dates",
    [
        ["2010-01-01", "2010-02-28"],
        ["2010-01-05", "2010-04-20"],
        ["2010-01-15", "2010-01-20"],
        ["2009-12-01", "2010-02-28"],
        ["2010-03-15", None, "2010-01-05"],
        [None, None],
        []
    ]
)
def test_time_series_coverage_optimized_consistency(
    dates
):
    import backend.analytics as analytics

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime(dates)
    })

    result = analytics.calculate_time_series_coverage(
        df
    )

    assert result["missing_months"] == (
        analytics.detect_missing_months(df)
    )

    assert result["partial_months"] == (
        analytics.detect_partial_boundary_months(df)
    )

    assert result["missing_month_count"] == len(
        result["missing_months"]
    )

    assert result["partial_month_count"] == len(
        result["partial_months"]
    )

def test_time_series_coverage_date_conversion_once(
    time_series_sales_data,
    monkeypatch
):
    import backend.analytics as analytics

    original_function = analytics.pd.to_datetime

    call_count = 0

    def tracked_function(*args, **kwargs):

        nonlocal call_count

        call_count += 1

        return original_function(
            *args,
            **kwargs
        )

    monkeypatch.setattr(
        analytics.pd,
        "to_datetime",
        tracked_function
    )

    analytics.calculate_time_series_coverage(
        time_series_sales_data
    )

    assert call_count == 1

def test_time_series_coverage_no_redundant_calls(
    time_series_sales_data,
    monkeypatch
):
    import backend.analytics as analytics

    def unexpected_call(*args, **kwargs):

        pytest.fail(
            "Redundant time series calculation"
        )

    for function_name in [
        "detect_missing_months",
        "detect_partial_boundary_months"
    ]:

        monkeypatch.setattr(
            analytics,
            function_name,
            unexpected_call
        )

    analytics.calculate_time_series_coverage(
        time_series_sales_data
    )

def test_sales_summary_time_series_coverage_called_once(
    time_series_sales_data,
    monkeypatch
):
    import backend.analytics as analytics

    original_function = (
        analytics.calculate_time_series_coverage
    )

    call_count = 0

    def tracked_function(*args, **kwargs):

        nonlocal call_count

        call_count += 1

        return original_function(
            *args,
            **kwargs
        )

    monkeypatch.setattr(
        analytics,
        "calculate_time_series_coverage",
        tracked_function
    )

    analytics.generate_sales_summary(
        time_series_sales_data
    )

    assert call_count == 1

def test_time_series_coverage_leap_year():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2012-02-01",
            "2012-02-29"
        ])
    })

    result = calculate_time_series_coverage(df)

    assert result["partial_months"] == []

    assert result["partial_month_count"] == 0

    assert result["missing_months"] == []

    assert result["monthly_coverage_rate"] == 100.0

def test_time_series_coverage_single_day():

    df = pd.DataFrame({
        "InvoiceDate": pd.to_datetime([
            "2010-06-15 08:30:00",
            "2010-06-15 18:30:00"
        ])
    })

    result = calculate_time_series_coverage(df)

    assert result["partial_months"] == [
        "2010-06"
    ]

    assert result["partial_month_count"] == 1

    assert result["missing_month_count"] == 0

    assert result["monthly_coverage_rate"] == 100.0

def test_customer_metrics_shared_invoice():

    df = pd.DataFrame({
        "Customer ID": [101, 102, 101],
        "Invoice": ["A", "A", "B"],
        "Quantity": [1, 2, 3],
        "Price": [10.0, 10.0, 10.0]
    })

    result = calculate_customer_metrics(df)

    assert result["total_customers"] == 2

    assert result["average_orders_per_customer"] == 1.0

    assert result["repeat_customers"] == 1

    assert result["single_purchase_customers"] == 1

    assert result["repeat_customer_rate"] == 50.0

    assert result["single_purchase_customer_rate"] == 50.0

def test_customer_metrics_missing_invoice():

    df = pd.DataFrame({
        "Customer ID": [101, 101, 102],
        "Invoice": ["A", None, None],
        "Quantity": [1, 2, 3],
        "Price": [10.0, 10.0, 10.0]
    })

    result = calculate_customer_metrics(df)

    assert result["total_customers"] == 2

    assert result["average_orders_per_customer"] == 0.5

    assert result["repeat_customers"] == 0

    assert result["single_purchase_customers"] == 2

    assert result["average_revenue_per_customer"] == 30.0

def test_customer_metrics_zero_total_revenue():

    df = pd.DataFrame({
        "Customer ID": [101, 102],
        "Invoice": ["A", "B"],
        "Quantity": [1, 2],
        "Price": [0.0, 0.0]
    })

    result = calculate_customer_metrics(df)

    assert result["total_customers"] == 2

    assert result["average_revenue_per_customer"] == 0.0

    assert result["customer_revenue_coverage"] == 0.0

    assert result["top_customer_revenue_share"] == 0.0

    assert result["customer_data_coverage"] == 100.0

@pytest.mark.parametrize(
    "top_n",
    [1, 2, 3]
)
def test_customer_metrics_equal_revenue(top_n):

    import backend.analytics as analytics

    df = pd.DataFrame({
        "Customer ID": [103, 101, 102],
        "Invoice": ["A", "B", "C"],
        "Quantity": [1, 2, 4],
        "Price": [100.0, 50.0, 25.0]
    })

    result = calculate_customer_metrics(
        df,
        top_n=top_n
    )

    expected = analytics.get_top_revenue_customers(
        df,
        top_n=top_n
    )

    pd.testing.assert_frame_equal(
        result["top_revenue_customers"],
        expected
    )

    assert result["top_customer_revenue_share"] == round(
        top_n / 3 * 100,
        2
    )

def test_customer_metrics_categorical_ids():

    df = pd.DataFrame({
        "Customer ID": pd.Categorical(
            [101, 101, 102],
            categories=[101, 102, 103]
        ),
        "Invoice": ["A", "B", "C"],
        "Quantity": [1, 2, 3],
        "Price": [10.0, 10.0, 10.0]
    })

    result = calculate_customer_metrics(df)

    assert result["total_customers"] == 2

    assert result["repeat_customers"] == 1

    assert result["single_purchase_customers"] == 1

    assert result["average_orders_per_customer"] == 1.5

    assert result["top_revenue_customers"][
        "Customer ID"
    ].tolist() == [101, 102]

def test_customer_metrics_strict_json(
    time_series_sales_data
):
    import backend.analytics as analytics

    result = calculate_customer_metrics(
        time_series_sales_data
    )

    serializable_result = {
        key: (
            analytics.dataframe_to_records(value)
            if isinstance(value, pd.DataFrame)
            else value
        )
        for key, value in result.items()
    }

    restored = json.loads(
        json.dumps(
            serializable_result,
            allow_nan=False
        )
    )

    assert restored == serializable_result

    assert len(restored) == 12

    assert isinstance(
        restored["top_revenue_customers"],
        list
    )

def test_customer_metrics_unknown_customer_revenue():

    df = pd.DataFrame({
        "Customer ID": [101, 102, None],
        "Invoice": ["A", "B", "C"],
        "Quantity": [1, 1, 1],
        "Price": [100.0, 200.0, 700.0]
    })

    result = calculate_customer_metrics(
        df,
        top_n=1
    )

    assert result["total_customers"] == 2

    assert result["customer_data_coverage"] == 66.67

    assert result["customer_revenue_coverage"] == 30.0

    assert result["top_customer_revenue_share"] == 20.0

    assert result["average_revenue_per_customer"] == 150.0

def test_monthly_metrics_shared_invoice_across_months():

    df = pd.DataFrame({
        "Invoice": ["A", "A", "B"],
        "InvoiceDate": pd.to_datetime([
            "2010-01-01",
            "2010-02-01",
            "2010-02-28"
        ]),
        "Quantity": [1, 2, 3],
        "Price": [100.0, 100.0, 100.0]
    })

    result = calculate_monthly_metrics(df)

    assert result["monthly_orders"][
        "Orders"
    ].tolist() == [1, 2]

    assert result["monthly_revenue"][
        "Revenue"
    ].tolist() == [100.0, 500.0]

    assert result["monthly_aov"][
        "AOV"
    ].tolist() == [100.0, 250.0]

    assert calculate_total_orders(df) == 2

def test_monthly_metrics_aov_raw_revenue_precision():

    df = pd.DataFrame({
        "Invoice": ["A", "B"],
        "InvoiceDate": pd.to_datetime([
            "2010-01-01",
            "2010-01-31"
        ]),
        "Quantity": [1, 1],
        "Price": [0.007, 0.007]
    })

    result = calculate_monthly_metrics(df)

    assert result["monthly_revenue"][
        "Revenue"
    ].iloc[0] == 0.01

    assert result["monthly_aov"][
        "AOV"
    ].iloc[0] == 0.01

def test_monthly_metrics_independent_frames(
    time_series_sales_data
):

    result = calculate_monthly_metrics(
        time_series_sales_data
    )

    original_orders = result[
        "monthly_orders"
    ].copy(deep=True)

    original_aov = result[
        "monthly_aov"
    ].copy(deep=True)

    result["monthly_revenue"].loc[
        0, "Month"
    ] = pd.Period("2025-01", freq="M")

    result["monthly_revenue"].loc[
        0, "Revenue"
    ] = 999999.0

    pd.testing.assert_frame_equal(
        result["monthly_orders"],
        original_orders
    )

    pd.testing.assert_frame_equal(
        result["monthly_aov"],
        original_aov
    )

def test_monthly_metrics_all_invoices_missing():

    df = pd.DataFrame({
        "Invoice": [None, None],
        "InvoiceDate": pd.to_datetime([
            "2010-01-01",
            "2010-01-31"
        ]),
        "Quantity": [2, 3],
        "Price": [10.0, 20.0]
    })

    result = calculate_monthly_metrics(df)

    assert result["monthly_orders"][
        "Orders"
    ].iloc[0] == 0

    assert result["monthly_revenue"][
        "Revenue"
    ].iloc[0] == 80.0

    assert result["monthly_units_sold"][
        "Units"
    ].iloc[0] == 5

    assert result["monthly_aov"][
        "AOV"
    ].iloc[0] == 0.0

def test_monthly_metrics_total_consistency(
    time_series_sales_data
):

    df = time_series_sales_data

    result = calculate_monthly_metrics(df)

    assert result["monthly_revenue"][
        "Revenue"
    ].sum() == pytest.approx(
        calculate_total_revenue(df)
    )

    assert result["monthly_orders"][
        "Orders"
    ].sum() == calculate_total_orders(df)

    assert result["monthly_units_sold"][
        "Units"
    ].sum() == calculate_total_units_sold(df)

def test_sales_summary_unrounded_customer_coverage():

    df = pd.DataFrame({
        "Invoice": ["A", "B"],
        "Customer ID": [101, None],
        "StockCode": ["A01", "B02"],
        "Description": ["Kalem", "Defter"],
        "Quantity": [1, 1],
        "Price": [0.004, 0.004],
        "InvoiceDate": pd.to_datetime([
            "2010-01-01",
            "2010-01-31"
        ])
    })

    result = generate_sales_summary(df)

    assert result["total_revenue"] == 0.01

    assert result["customer_revenue_coverage"] == 50.0

    assert result["top_customer_revenue_share"] == 50.0

def test_average_order_value_without_valid_invoices():
    df = pd.DataFrame({
        "Invoice": [None, None],
        "Quantity": [2, 3],
        "Price": [10.0, 20.0],
    })

    assert not df.empty
    assert calculate_total_revenue(df) == 80.0
    assert calculate_total_orders(df) == 0
    assert calculate_average_order_value(df) == 0.0
