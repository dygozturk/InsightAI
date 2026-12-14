
import pandas as pd
import pytest

from backend.data_loader import (
    RETAIL_DTYPES,
    load_dataset,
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
