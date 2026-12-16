
import pandas as pd
import pytest

from backend.schema_mapping import (
    RETAIL_COLUMN_ALIASES,
    normalize_mapping_key,
    build_alias_lookup,
    map_retail_columns,
)


@pytest.mark.parametrize(
    "canonical_name, alias",
    [
        (canonical_name, alias)
        for canonical_name, aliases
        in RETAIL_COLUMN_ALIASES.items()
        for alias in aliases
    ],
)
def test_supported_column_aliases(
    canonical_name, alias
):
    df = pd.DataFrame({alias: ["001"]})

    result = map_retail_columns(df)

    assert list(result.columns) == [canonical_name]
    assert result.iloc[0, 0] == "001"


@pytest.mark.parametrize(
    "column, expected",
    [
        ("  ORDER ID  ", "Invoice"),
        ("customer   id", "Customer ID"),
        ("  unit price ", "Price"),
        ("ÜRÜN KODU", "StockCode"),
        ("  qTy  ", "Quantity"),
    ],
)
def test_mapping_case_and_whitespace(
    column, expected
):
    df = pd.DataFrame({column: [1]})

    result = map_retail_columns(df)

    assert list(result.columns) == [expected]


def test_normalize_mapping_key():
    assert normalize_mapping_key(
        "  Customer   ID "
    ) == "customer id"


def test_build_alias_lookup():
    lookup = build_alias_lookup()

    assert lookup["orderid"] == "Invoice"
    assert lookup["sku"] == "StockCode"
    assert lookup["unitprice"] == "Price"


def test_complete_english_schema_mapping():
    df = pd.DataFrame({
        "OrderID": ["001"],
        "ProductCode": ["A01"],
        "ProductName": ["Kalem"],
        "Qty": [5],
        "OrderDate": ["2026-01-01"],
        "UnitPrice": [10.5],
        "CustomerID": ["0101"],
        "CountryName": ["UK"],
    })

    result = map_retail_columns(df)

    assert list(result.columns) == [
        "Invoice",
        "StockCode",
        "Description",
        "Quantity",
        "InvoiceDate",
        "Price",
        "Customer ID",
        "Country",
    ]

    assert result.loc[0, "Invoice"] == "001"
    assert result.loc[0, "Customer ID"] == "0101"


def test_complete_turkish_schema_mapping():
    df = pd.DataFrame({
        "Sipariş No": ["001"],
        "Ürün Kodu": ["A01"],
        "Ürün Adı": ["Kalem"],
        "Adet": [5],
        "Sipariş Tarihi": ["2026-01-01"],
        "Birim Fiyat": [10.5],
        "Müşteri No": ["0101"],
        "Ülke": ["Türkiye"],
    })

    result = map_retail_columns(df)

    assert list(result.columns) == [
        "Invoice",
        "StockCode",
        "Description",
        "Quantity",
        "InvoiceDate",
        "Price",
        "Customer ID",
        "Country",
    ]


@pytest.mark.parametrize(
    "columns",
    [
        ["Price", "UnitPrice"],
        ["Invoice", "OrderID"],
        ["CustomerID", "Customer ID"],
        ["Qty", "Adet"],
        ["Extra", "extra"],
        ["Price", "Price"],
    ],
)
def test_mapping_conflicts_rejected(columns):
    df = pd.DataFrame(
        [[1, 2]],
        columns=columns,
    )

    with pytest.raises(
        ValueError,
        match="Duplicate column names",
    ):
        map_retail_columns(df)


@pytest.mark.parametrize(
    "column",
    ["", " ", "   "],
)
def test_empty_column_names_rejected(column):
    df = pd.DataFrame({column: [1]})

    with pytest.raises(
        ValueError,
        match="Column names cannot be empty",
    ):
        map_retail_columns(df)


@pytest.mark.parametrize(
    "column",
    [123, None, 1.5],
)
def test_non_string_column_names_rejected(column):
    df = pd.DataFrame(
        [[1]],
        columns=[column],
    )

    with pytest.raises(
        ValueError,
        match="Column names must be strings",
    ):
        map_retail_columns(df)


@pytest.mark.parametrize(
    "invalid_input",
    [None, [], {}, "invalid"],
)
def test_invalid_mapping_input(invalid_input):
    with pytest.raises(
        TypeError,
        match="Input must be a pandas DataFrame",
    ):
        map_retail_columns(invalid_input)


def test_extra_columns_preserved():
    df = pd.DataFrame({
        "OrderID": ["001"],
        "Category": ["Stationery"],
        "Region": ["Europe"],
        "Total": [100],
        "Revenue": [100],
        "Amount": [100],
    })

    result = map_retail_columns(df)

    assert list(result.columns) == [
        "Invoice",
        "Category",
        "Region",
        "Total",
        "Revenue",
        "Amount",
    ]

    assert "Price" not in result.columns


def test_mapping_does_not_modify_input():
    df = pd.DataFrame({
        "OrderID": ["001"],
        "Qty": [5],
    })

    original = df.copy(deep=True)

    map_retail_columns(df)

    pd.testing.assert_frame_equal(df, original)


def test_mapping_is_idempotent():
    df = pd.DataFrame({
        "OrderID": ["001"],
        "UnitPrice": [10.5],
    })

    first_result = map_retail_columns(df)
    second_result = map_retail_columns(first_result)

    pd.testing.assert_frame_equal(
        first_result,
        second_result,
    )


def test_mapping_preserves_index_and_values():
    df = pd.DataFrame({
        "OrderID": ["001", "002"],
        "Qty": [5, 10],
    }, index=[10, 20])

    result = map_retail_columns(df)

    assert result.index.tolist() == [10, 20]
    assert result["Invoice"].tolist() == ["001", "002"]
    assert result["Quantity"].tolist() == [5, 10]


def test_mapping_preserves_empty_dataframe():
    df = pd.DataFrame(
        columns=["OrderID", "Qty"]
    )

    result = map_retail_columns(df)

    assert result.empty
    assert list(result.columns) == [
        "Invoice",
        "Quantity",
    ]

def test_alias_lookup_rejects_conflicting_definitions(
    monkeypatch,
):
    conflicting_aliases = {
        "Invoice": (
            "Invoice",
            "Shared Alias",
        ),
        "StockCode": (
            "StockCode",
            " shared alias ",
        ),
    }

    monkeypatch.setattr(
        "backend.schema_mapping.RETAIL_COLUMN_ALIASES",
        conflicting_aliases,
    )

    with pytest.raises(
        ValueError,
        match="Conflicting schema alias",
    ):
        build_alias_lookup()


def test_alias_lookup_accepts_same_canonical_alias():
    lookup = build_alias_lookup()

    for canonical_name, aliases in RETAIL_COLUMN_ALIASES.items():
        for alias in aliases:
            assert lookup[
                normalize_mapping_key(alias)
            ] == canonical_name
