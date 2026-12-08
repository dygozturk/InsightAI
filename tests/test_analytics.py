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
    calculate_monthly_revenue_growth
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
        "monthly_revenue_growth"
    }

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
        {"Month": "2009-12", "GrowthRate": None},
        {"Month": "2010-01", "GrowthRate": 50.0},
        {"Month": "2010-02", "GrowthRate": -20.0}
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
        {"Month": "2009-12", "GrowthRate": None},
        {"Month": "2010-01", "GrowthRate": 50.0},
        {"Month": "2010-02", "GrowthRate": 0.0}
    ]

    assert restored_summary["monthly_revenue_growth"] == expected

    assert restored_summary == summary
