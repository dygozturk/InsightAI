import pandas as pd
import pytest

from backend.data_loader import (
    RETAIL_DTYPES,
    load_dataset,
    resolve_retail_dtypes,
    validate_file,
)


@pytest.fixture
def sample_data():
    return pd.DataFrame({
        "Invoice": ["001", "002", "003"],
        "StockCode": ["A01", "B02", "C03"],
        "Quantity": [5, 10, 15],
        "Price": [10.0, 20.0, 30.0],
    })


@pytest.fixture
def csv_file(tmp_path, sample_data):
    path = tmp_path / "sample.csv"
    sample_data.to_csv(path, index=False)
    return path


@pytest.fixture
def excel_file(tmp_path, sample_data):
    path = tmp_path / "sample.xlsx"

    with pd.ExcelWriter(
        path, engine="openpyxl"
    ) as writer:
        sample_data.to_excel(
            writer,
            sheet_name="Sales",
            index=False,
        )

        sample_data.iloc[:1].to_excel(
            writer,
            sheet_name="Summary",
            index=False,
        )

    return path


def test_validate_existing_file(csv_file):
    assert validate_file(csv_file) == csv_file


def test_load_csv(csv_file, sample_data):
    result = load_dataset(
        csv_file,
        dtype=RETAIL_DTYPES,
    )

    pd.testing.assert_frame_equal(
        result, sample_data
    )


def test_load_excel(excel_file, sample_data):
    result = load_dataset(
        excel_file,
        dtype={
            **RETAIL_DTYPES,
            "Price": float,
        },
    )

    pd.testing.assert_frame_equal(
        result, sample_data
    )


def test_load_excel_named_sheet(excel_file):
    result = load_dataset(
        excel_file,
        sheet_name="Summary",
    )

    assert len(result) == 1


def test_load_excel_indexed_sheet(excel_file):
    result = load_dataset(
        excel_file,
        sheet_name=1,
    )

    assert len(result) == 1


def test_invalid_excel_sheet(excel_file):
    with pytest.raises(
        ValueError,
        match="Unable to read dataset",
    ):
        load_dataset(
            excel_file,
            sheet_name="Unknown",
        )


@pytest.mark.parametrize("file_format", ["csv", "xlsx"])
def test_load_limited_rows(
    file_format, csv_file, excel_file
):
    path = (
        csv_file
        if file_format == "csv"
        else excel_file
    )

    result = load_dataset(path, nrows=2)

    assert len(result) == 2


@pytest.mark.parametrize(
    "invalid_nrows",
    [0, -1, 1.5, "10", True],
)
def test_invalid_nrows(csv_file, invalid_nrows):
    with pytest.raises(
        ValueError,
        match="nrows must be a positive integer",
    ):
        load_dataset(
            csv_file,
            nrows=invalid_nrows,
        )


def test_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_dataset(
            tmp_path / "missing.csv"
        )


def test_directory_instead_of_file(tmp_path):
    with pytest.raises(
        ValueError,
        match="not a file",
    ):
        load_dataset(tmp_path)


@pytest.mark.parametrize(
    "extension",
    [".txt", ".pdf", ".xls", ".json"],
)
def test_unsupported_format(tmp_path, extension):
    path = tmp_path / f"sample{extension}"
    path.write_text("sample", encoding="utf-8")

    with pytest.raises(
        ValueError,
        match="Unsupported file format",
    ):
        load_dataset(path)


def test_empty_file(tmp_path):
    path = tmp_path / "empty.csv"
    path.touch()

    with pytest.raises(
        ValueError,
        match="File is empty",
    ):
        load_dataset(path)


def test_csv_without_rows(tmp_path):
    path = tmp_path / "headers.csv"
    path.write_text(
        "Invoice,Quantity\n",
        encoding="utf-8",
    )

    with pytest.raises(
        ValueError,
        match="Dataset contains no rows",
    ):
        load_dataset(path)


def test_excel_without_rows(tmp_path):
    path = tmp_path / "empty.xlsx"

    pd.DataFrame(
        columns=["Invoice", "Quantity"]
    ).to_excel(path, index=False)

    with pytest.raises(
        ValueError,
        match="Dataset contains no rows",
    ):
        load_dataset(path)


def test_corrupted_excel(tmp_path):
    path = tmp_path / "corrupted.xlsx"
    path.write_bytes(b"invalid excel content")

    with pytest.raises(
        ValueError,
        match="Invalid or corrupted Excel file",
    ):
        load_dataset(path)


def test_file_size_limit(csv_file, monkeypatch):
    monkeypatch.setattr(
        "backend.data_loader.MAX_FILE_SIZE_BYTES",
        1,
    )

    with pytest.raises(
        ValueError,
        match="File size exceeds",
    ):
        load_dataset(csv_file)


def test_excel_uncompressed_size_limit(
    excel_file, monkeypatch
):
    monkeypatch.setattr(
        "backend.data_loader.MAX_UNCOMPRESSED_SIZE_BYTES",
        1,
    )

    with pytest.raises(
        ValueError,
        match="Uncompressed Excel size exceeds limit",
    ):
        load_dataset(excel_file)


def test_uppercase_extension(csv_file):
    new_path = csv_file.with_suffix(".CSV")
    csv_file.rename(new_path)

    result = load_dataset(new_path)

    assert len(result) == 3


def test_csv_custom_delimiter(tmp_path):
    path = tmp_path / "semicolon.csv"

    path.write_text(
        "Invoice;Quantity\n001;5\n",
        encoding="utf-8",
    )

    result = load_dataset(
        path,
        delimiter=";",
        dtype=RETAIL_DTYPES,
    )

    assert result.loc[0, "Invoice"] == "001"
    assert result.loc[0, "Quantity"] == 5


def test_csv_custom_encoding(tmp_path):
    path = tmp_path / "turkish.csv"

    path.write_text(
        "Description,Quantity\nÇanta,5\n",
        encoding="cp1254",
    )

    result = load_dataset(
        path,
        encoding="cp1254",
    )

    assert result.loc[0, "Description"] == "Çanta"


def test_malformed_csv(tmp_path):
    path = tmp_path / "malformed.csv"

    path.write_text(
        'Invoice,Quantity\n"001,5\n',
        encoding="utf-8",
    )

    with pytest.raises(
        ValueError,
        match="Unable to read dataset",
    ):
        load_dataset(path)


def test_invalid_csv_encoding(tmp_path):
    path = tmp_path / "invalid_encoding.csv"
    path.write_bytes(b"Description\n\xff\n")

    with pytest.raises(
        ValueError,
        match="Unable to read dataset",
    ):
        load_dataset(path)


def test_load_dataset_preserves_source(csv_file):
    original_content = csv_file.read_bytes()

    load_dataset(csv_file)

    assert csv_file.read_bytes() == original_content

@pytest.mark.parametrize(
    "column",
    [
        "Invoice",
        "InvoiceNo",
        "Invoice No",
        "OrderID",
        "Order ID",
        "Fatura No",
        "Sipari\u015f No",
        "  order id  ",
        "ORDER ID",
        "Order   ID",
        "StockCode",
        "Stock Code",
        "ProductCode",
        "Product ID",
        "SKU",
        "\u00dcr\u00fcn Kodu",
        "Customer ID",
        "CustomerID",
        "CustomerCode",
        "Customer Code",
        "M\u00fc\u015fteri No",
        "M\u00fc\u015fteri Kodu",
    ],
)
def test_resolve_identifier_dtypes(column):
    result = resolve_retail_dtypes(
        pd.Index([column])
    )

    assert result == {column: str}


def test_resolve_ignores_non_identifier_columns():
    columns = pd.Index([
        "Quantity",
        "Price",
        "Description",
        "Country",
        "Unknown",
    ])

    result = resolve_retail_dtypes(columns)

    assert result == {}


def test_resolve_multiple_identifier_columns():
    columns = pd.Index([
        "OrderID",
        "SKU",
        "CustomerCode",
        "Quantity",
    ])

    result = resolve_retail_dtypes(columns)

    assert result == {
        "OrderID": str,
        "SKU": str,
        "CustomerCode": str,
    }


def test_resolve_custom_dtype():
    result = resolve_retail_dtypes(
        pd.Index(["OrderID", "Price"]),
        dtype={"Price": float},
    )

    assert result == {
        "OrderID": str,
        "Price": float,
    }


def test_resolve_custom_identifier_override():
    result = resolve_retail_dtypes(
        pd.Index(["OrderID"]),
        dtype={"OrderID": int},
    )

    assert result == {"OrderID": int}


def test_resolve_canonical_dtype_override():
    result = resolve_retail_dtypes(
        pd.Index(["OrderID"]),
        dtype={"Invoice": int},
    )

    assert result == {"OrderID": int}


def test_resolve_actual_column_override_priority():
    result = resolve_retail_dtypes(
        pd.Index(["OrderID"]),
        dtype={
            "Invoice": int,
            "OrderID": str,
        },
    )

    assert result == {"OrderID": str}


def test_resolve_preserves_dtype_dictionary():
    dtype = {"Price": float}
    original = dtype.copy()

    resolve_retail_dtypes(
        pd.Index(["OrderID", "Price"]),
        dtype=dtype,
    )

    assert dtype == original


def test_resolve_ignores_absent_dtype_columns():
    result = resolve_retail_dtypes(
        pd.Index(["OrderID"]),
        dtype={"Unknown": float},
    )

    assert result == {"OrderID": str}


def test_resolve_empty_columns():
    result = resolve_retail_dtypes(
        pd.Index([])
    )

    assert result == {}

@pytest.mark.parametrize(
    "file_format",
    ["csv", "xlsx"],
)
@pytest.mark.parametrize(
    "column_names",
    [
        ("Invoice", "StockCode", "Customer ID"),
        ("OrderID", "SKU", "CustomerCode"),
        ("  order id  ", "PRODUCT CODE", "customer id"),
        (
            "Sipari\u015f No",
            "\u00dcr\u00fcn Kodu",
            "M\u00fc\u015fteri No",
        ),
    ],
)
def test_load_preserves_identifier_leading_zeros(
    tmp_path,
    file_format,
    column_names,
):
    invoice, product, customer = column_names

    source = pd.DataFrame({
        invoice: ["000123", "000124"],
        product: ["00045", "00046"],
        customer: ["00001", "00002"],
        "Quantity": [5, 10],
        "Price": [10.5, 20.5],
    })

    path = tmp_path / f"identifiers.{file_format}"

    if file_format == "csv":
        source.to_csv(path, index=False)
    else:
        source.to_excel(path, index=False)

    result = load_dataset(path)

    assert result[invoice].tolist() == [
        "000123", "000124"
    ]

    assert result[product].tolist() == [
        "00045", "00046"
    ]

    assert result[customer].tolist() == [
        "00001", "00002"
    ]

    assert result["Quantity"].tolist() == [5, 10]

    assert result["Price"].tolist() == [
        10.5, 20.5
    ]

    assert list(result.columns) == list(source.columns)


@pytest.mark.parametrize(
    "file_format",
    ["csv", "xlsx"],
)
def test_load_alias_with_retail_dtypes(
    tmp_path,
    file_format,
):
    source = pd.DataFrame({
        "OrderID": ["000123"],
        "SKU": ["00045"],
        "CustomerCode": ["00001"],
    })

    path = tmp_path / f"aliases.{file_format}"

    if file_format == "csv":
        source.to_csv(path, index=False)
    else:
        source.to_excel(path, index=False)

    result = load_dataset(
        path,
        dtype=RETAIL_DTYPES,
    )

    assert result.loc[0, "OrderID"] == "000123"
    assert result.loc[0, "SKU"] == "00045"
    assert result.loc[0, "CustomerCode"] == "00001"


@pytest.mark.parametrize(
    "file_format",
    ["csv", "xlsx"],
)
def test_load_custom_dtype_override(
    tmp_path,
    file_format,
):
    source = pd.DataFrame({
        "OrderID": ["000123"],
        "Quantity": [5],
    })

    path = tmp_path / f"override.{file_format}"

    if file_format == "csv":
        source.to_csv(path, index=False)
    else:
        source.to_excel(path, index=False)

    result = load_dataset(
        path,
        dtype={"OrderID": int},
    )

    assert result.loc[0, "OrderID"] == 123

    assert pd.api.types.is_integer_dtype(
        result["OrderID"]
    )


@pytest.mark.parametrize(
    "file_format",
    ["csv", "xlsx"],
)
def test_load_preserves_missing_customer(
    tmp_path,
    file_format,
):
    source = pd.DataFrame({
        "OrderID": ["000123", "000124"],
        "CustomerCode": ["00001", None],
    })

    path = tmp_path / f"missing.{file_format}"

    if file_format == "csv":
        source.to_csv(path, index=False)
    else:
        source.to_excel(path, index=False)

    result = load_dataset(path)

    assert result.loc[0, "CustomerCode"] == "00001"

    assert pd.isna(
        result.loc[1, "CustomerCode"]
    )

def test_load_alias_custom_delimiter(tmp_path):
    path = tmp_path / "aliases.csv"

    path.write_text(
        "OrderID;SKU;Quantity\n000123;00045;5\n",
        encoding="utf-8",
    )

    result = load_dataset(
        path,
        delimiter=";",
    )

    assert result.loc[0, "OrderID"] == "000123"
    assert result.loc[0, "SKU"] == "00045"
    assert result.loc[0, "Quantity"] == 5


def test_load_alias_custom_encoding(tmp_path):
    path = tmp_path / "turkish_aliases.csv"

    path.write_text(
        "Sipari\u015f No,\u00dcr\u00fcn Kodu\n"
        "000123,00045\n",
        encoding="cp1254",
    )

    result = load_dataset(
        path,
        encoding="cp1254",
    )

    assert result.loc[0, "Sipari\u015f No"] == "000123"
    assert result.loc[0, "\u00dcr\u00fcn Kodu"] == "00045"


def test_load_alias_selected_excel_sheet(tmp_path):
    path = tmp_path / "multiple_sheets.xlsx"

    with pd.ExcelWriter(
        path,
        engine="openpyxl",
    ) as writer:

        pd.DataFrame({
            "Unknown": [123],
        }).to_excel(
            writer,
            sheet_name="First",
            index=False,
        )

        pd.DataFrame({
            "OrderID": ["000123"],
            "SKU": ["00045"],
        }).to_excel(
            writer,
            sheet_name="Sales",
            index=False,
        )

    result = load_dataset(
        path,
        sheet_name="Sales",
    )

    assert result.loc[0, "OrderID"] == "000123"
    assert result.loc[0, "SKU"] == "00045"


@pytest.mark.parametrize(
    "file_format",
    ["csv", "xlsx"],
)
def test_load_alias_with_nrows(
    tmp_path,
    file_format,
):
    source = pd.DataFrame({
        "OrderID": [
            "000123",
            "000124",
            "000125",
        ],
    })

    path = tmp_path / f"limited.{file_format}"

    if file_format == "csv":
        source.to_csv(path, index=False)
    else:
        source.to_excel(path, index=False)

    result = load_dataset(
        path,
        nrows=2,
    )

    assert len(result) == 2

    assert result["OrderID"].tolist() == [
        "000123",
        "000124",
    ]

def test_resolve_ignores_non_string_column_names():
    columns = pd.Index([
        123,
        None,
        "OrderID",
        "SKU",
        "Quantity",
    ])

    result = resolve_retail_dtypes(columns)

    assert result == {
        "OrderID": str,
        "SKU": str,
    }


@pytest.mark.parametrize(
    "content",
    ["\n", "   \n", "\n\n\n"],
)
def test_csv_without_readable_data(tmp_path, content):
    path = tmp_path / "blank.csv"

    path.write_text(
        content,
        encoding="utf-8",
    )

    with pytest.raises(
        ValueError,
        match="Dataset contains no readable data",
    ):
        load_dataset(path)
