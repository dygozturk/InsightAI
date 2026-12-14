
import numpy as np
import pandas as pd
import pytest

from backend.data_validation import (
    REQUIRED_RETAIL_COLUMNS,
    normalize_column_names,
    validate_retail_dataset,
)


@pytest.fixture
def retail_data():
    return pd.DataFrame({
        "Invoice": ["001", "002", "003"],
        "StockCode": ["A01", "B02", "C03"],
        "Description": ["Kalem", "Defter", "Silgi"],
        "Quantity": [5, 10, 15],
        "InvoiceDate": pd.to_datetime([
            "2009-12-01",
            "2009-12-02",
            "2009-12-03",
        ]),
        "Price": [10.5, 20.5, 30.5],
        "Customer ID": ["101", "102", "103"],
        "Country": ["UK", "UK", "France"],
    })


def test_validate_valid_dataset(retail_data):
    result = validate_retail_dataset(retail_data)

    assert len(result) == 3
    assert list(result.columns) == list(
        REQUIRED_RETAIL_COLUMNS
    )


def test_normalize_column_names(retail_data):
    retail_data.columns = [
        f"  {column.lower()}  "
        for column in retail_data.columns
    ]

    result = normalize_column_names(retail_data)

    assert list(result.columns) == list(
        REQUIRED_RETAIL_COLUMNS
    )


def test_normalize_internal_spaces(retail_data):
    df = retail_data.rename(
        columns={"Customer ID": "Customer   ID"}
    )

    result = validate_retail_dataset(df)

    assert "Customer ID" in result.columns


@pytest.mark.parametrize(
    "missing_column",
    REQUIRED_RETAIL_COLUMNS,
)
def test_missing_required_column(
    retail_data, missing_column
):
    df = retail_data.drop(
        columns=[missing_column]
    )

    with pytest.raises(
        ValueError,
        match="Missing required columns",
    ):
        validate_retail_dataset(df)


def test_duplicate_column_names(retail_data):
    df = retail_data.copy()
    df[" quantity "] = df["Quantity"]

    with pytest.raises(
        ValueError,
        match="Duplicate column names",
    ):
        validate_retail_dataset(df)


def test_duplicate_extra_columns(retail_data):
    df = retail_data.copy()
    df["Extra"] = 1
    df["extra"] = 2

    with pytest.raises(
        ValueError,
        match="Duplicate column names",
    ):
        validate_retail_dataset(df)


def test_empty_column_name(retail_data):
    df = retail_data.rename(
        columns={"Country": "   "}
    )

    with pytest.raises(
        ValueError,
        match="Column names cannot be empty",
    ):
        validate_retail_dataset(df)


def test_non_string_column_name(retail_data):
    df = retail_data.rename(
        columns={"Country": 123}
    )

    with pytest.raises(
        ValueError,
        match="Column names must be strings",
    ):
        validate_retail_dataset(df)


def test_extra_columns_preserved(retail_data):
    df = retail_data.copy()
    df["Region"] = "Europe"

    result = validate_retail_dataset(df)

    assert "Region" in result.columns


@pytest.mark.parametrize(
    "column",
    ["Quantity", "Price"],
)
def test_numeric_string_conversion(
    retail_data, column
):
    retail_data[column] = (
        retail_data[column].astype(str)
    )

    result = validate_retail_dataset(retail_data)

    assert pd.api.types.is_numeric_dtype(
        result[column]
    )


@pytest.mark.parametrize(
    "column",
    ["Quantity", "Price"],
)
def test_invalid_numeric_values(
    retail_data, column
):
    retail_data[column] = (
        retail_data[column].astype(object)
    )
    retail_data.loc[0, column] = "abc"

    with pytest.raises(
        ValueError,
        match=f"Invalid numeric values in {column}",
    ):
        validate_retail_dataset(retail_data)


@pytest.mark.parametrize(
    "column",
    ["Quantity", "Price"],
)
@pytest.mark.parametrize(
    "value",
    [np.inf, -np.inf],
)
def test_infinite_numeric_values(
    retail_data, column, value
):
    retail_data[column] = (
        retail_data[column].astype(float)
    )
    retail_data.loc[0, column] = value

    with pytest.raises(
        ValueError,
        match=f"Infinite values in {column}",
    ):
        validate_retail_dataset(retail_data)


def test_negative_quantity_preserved(retail_data):
    retail_data.loc[0, "Quantity"] = -5

    result = validate_retail_dataset(retail_data)

    assert result.loc[0, "Quantity"] == -5


def test_zero_price_preserved(retail_data):
    retail_data.loc[0, "Price"] = 0.0

    result = validate_retail_dataset(retail_data)

    assert result.loc[0, "Price"] == 0.0


def test_date_string_conversion(retail_data):
    retail_data["InvoiceDate"] = [
        "2009-12-01",
        "2009-12-02",
        "2009-12-03",
    ]

    result = validate_retail_dataset(retail_data)

    assert pd.api.types.is_datetime64_any_dtype(
        result["InvoiceDate"]
    )


def test_invalid_date(retail_data):
    retail_data["InvoiceDate"] = [
        "2009-12-01",
        "invalid_date",
        "2009-12-03",
    ]

    with pytest.raises(
        ValueError,
        match="Invalid dates in InvoiceDate",
    ):
        validate_retail_dataset(retail_data)


@pytest.mark.parametrize(
    "column",
    [
        "Invoice",
        "StockCode",
        "Quantity",
        "Price",
        "InvoiceDate",
    ],
)
def test_missing_critical_values(
    retail_data, column
):
    retail_data.loc[0, column] = None

    with pytest.raises(
        ValueError,
        match=f"Missing values in {column}",
    ):
        validate_retail_dataset(retail_data)


def test_missing_customer_preserved(retail_data):
    retail_data.loc[0, "Customer ID"] = None

    result = validate_retail_dataset(retail_data)

    assert pd.isna(result.loc[0, "Customer ID"])


def test_missing_description_preserved(retail_data):
    retail_data.loc[0, "Description"] = None

    result = validate_retail_dataset(retail_data)

    assert pd.isna(result.loc[0, "Description"])


def test_text_whitespace_removed(retail_data):
    retail_data.loc[0, "Invoice"] = "  001  "

    result = validate_retail_dataset(retail_data)

    assert result.loc[0, "Invoice"] == "001"


def test_blank_invoice_rejected(retail_data):
    retail_data.loc[0, "Invoice"] = "   "

    with pytest.raises(
        ValueError,
        match="Missing values in Invoice",
    ):
        validate_retail_dataset(retail_data)


def test_blank_customer_normalized(retail_data):
    retail_data.loc[0, "Customer ID"] = "   "

    result = validate_retail_dataset(retail_data)

    assert pd.isna(result.loc[0, "Customer ID"])


def test_leading_zeros_preserved(retail_data):
    result = validate_retail_dataset(retail_data)

    assert result.loc[0, "Invoice"] == "001"


def test_empty_dataset():
    df = pd.DataFrame(
        columns=REQUIRED_RETAIL_COLUMNS
    )

    with pytest.raises(
        ValueError,
        match="Dataset contains no rows",
    ):
        validate_retail_dataset(df)


@pytest.mark.parametrize(
    "invalid_input",
    [None, [], {}, "invalid"],
)
def test_invalid_input_type(invalid_input):
    with pytest.raises(
        TypeError,
        match="Input must be a pandas DataFrame",
    ):
        validate_retail_dataset(invalid_input)


def test_validation_does_not_modify_input(
    retail_data,
):
    original = retail_data.copy(deep=True)

    validate_retail_dataset(retail_data)

    pd.testing.assert_frame_equal(
        retail_data, original
    )


@pytest.mark.parametrize(
    "column",
    ["Quantity", "Price"],
)
@pytest.mark.parametrize(
    "value",
    [True, False, np.bool_(True)],
)
def test_boolean_numeric_values(
    retail_data, column, value
):
    retail_data[column] = (
        retail_data[column].astype(object)
    )

    retail_data.loc[0, column] = value

    with pytest.raises(
        ValueError,
        match=f"Boolean values in {column}",
    ):
        validate_retail_dataset(retail_data)


@pytest.mark.parametrize(
    "value",
    [1.5, -2.5, "3.75"],
)
def test_fractional_quantity(
    retail_data, value
):
    retail_data["Quantity"] = (
        retail_data["Quantity"].astype(object)
    )

    retail_data.loc[0, "Quantity"] = value

    with pytest.raises(
        ValueError,
        match="Fractional values in Quantity",
    ):
        validate_retail_dataset(retail_data)


def test_whole_number_float_quantity(retail_data):
    retail_data["Quantity"] = [5.0, 10.0, 15.0]

    result = validate_retail_dataset(retail_data)

    assert result["Quantity"].tolist() == [
        5, 10, 15
    ]


@pytest.mark.parametrize(
    "value",
    [12345, 45000.5, True],
)
def test_numeric_invoice_date(
    retail_data, value
):
    retail_data["InvoiceDate"] = (
        retail_data["InvoiceDate"].astype(object)
    )

    retail_data.loc[0, "InvoiceDate"] = value

    with pytest.raises(
        ValueError,
        match="Numeric values in InvoiceDate",
    ):
        validate_retail_dataset(retail_data)


def test_timezone_aware_dates(retail_data):
    retail_data["InvoiceDate"] = pd.to_datetime(
        [
            "2009-12-01",
            "2009-12-02",
            "2009-12-03",
        ],
        utc=True,
    )

    with pytest.raises(
        ValueError,
        match="Timezone-aware dates",
    ):
        validate_retail_dataset(retail_data)


def test_mixed_date_formats(retail_data):
    retail_data["InvoiceDate"] = [
        "2009-12-01",
        "2009/12/02",
        "2009-12-03 14:30:00",
    ]

    result = validate_retail_dataset(retail_data)

    assert result["InvoiceDate"].dt.day.tolist() == [
        1, 2, 3
    ]


def test_fractional_price_allowed(retail_data):
    retail_data["Price"] = [10.25, 20.75, 30.99]

    result = validate_retail_dataset(retail_data)

    assert result["Price"].tolist() == [
        10.25, 20.75, 30.99
    ]
