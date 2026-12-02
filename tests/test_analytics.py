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
    calculate_average_revenue_per_customer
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
        "Price": [10.0, 50.0, 10.0]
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
        "Price": [10.0, 25.0]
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
        "Price": [10.0, 50.0, 5.0]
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
        "Price"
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
        "Price": [10.0, 25.0]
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
        "Price": [10.0, 25.0]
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
        "repeat_customer_rate"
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
        "Price": [10.0, 20.0, 5.0]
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
        "Price": [10.0, 25.0, 5.0, 15.0]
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
        "Price": [10.0, 20.0, 5.0, 15.0, 30.0, 8.0]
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
        "Price": [10.0, 20.0, 5.0, 15.0, 30.0, 8.0]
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
