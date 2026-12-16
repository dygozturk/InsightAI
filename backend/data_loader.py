from pathlib import Path
from zipfile import BadZipFile, ZipFile

import pandas as pd
from openpyxl.utils.exceptions import InvalidFileException

from backend.schema_mapping import (
    build_alias_lookup,
    normalize_mapping_key,
)

SUPPORTED_EXTENSIONS = {".csv", ".xlsx"}
MAX_FILE_SIZE_MB = 100
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024
MAX_UNCOMPRESSED_SIZE_BYTES = 500 * 1024 * 1024

RETAIL_DTYPES = {
    "Invoice": str,
    "StockCode": str,
    "Customer ID": str,
}

def resolve_retail_dtypes(
    columns: pd.Index,
    dtype: dict | None = None,
) -> dict:
    """
    Standart ve alternatif kimlik sutunlarinin
    metin olarak okunmasini saglar.

    Kullanici tarafindan belirtilen veri tipleri
    otomatik tanimlanan veri tiplerinden onceliklidir.
    """

    lookup = build_alias_lookup()

    resolved_dtypes = {}

    for column in columns:
        if not isinstance(column, str):
            continue

        canonical_name = lookup.get(
            normalize_mapping_key(column)
        )

        if canonical_name in RETAIL_DTYPES:
            resolved_dtypes[column] = RETAIL_DTYPES[
                canonical_name
            ]

        if dtype is not None:
            if canonical_name in dtype:
                resolved_dtypes[column] = dtype[
                    canonical_name
                ]

            if column in dtype:
                resolved_dtypes[column] = dtype[column]

    return resolved_dtypes

def validate_file(file_path: str | Path) -> Path:
    """Veri dosyasinin temel kontrollerini yapar."""

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"File not found: {path}"
        )

    if not path.is_file():
        raise ValueError(
            "The provided path is not a file."
        )

    if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file format: {path.suffix}"
        )

    file_size = path.stat().st_size

    if file_size == 0:
        raise ValueError("File is empty.")

    if file_size > MAX_FILE_SIZE_BYTES:
        raise ValueError(
            f"File size exceeds {MAX_FILE_SIZE_MB} MB."
        )

    return path


def validate_excel_archive(path: Path) -> None:
    """Excel arsivinin acilmis boyutunu kontrol eder."""

    try:
        with ZipFile(path) as archive:
            total_size = sum(
                item.file_size
                for item in archive.infolist()
            )

            if total_size > MAX_UNCOMPRESSED_SIZE_BYTES:
                raise ValueError(
                    "Uncompressed Excel size exceeds limit."
                )

    except BadZipFile as exc:
        raise ValueError(
            "Invalid or corrupted Excel file."
        ) from exc


def load_dataset(
    file_path: str | Path,
    sheet_name: str | int = 0,
    nrows: int | None = None,
    dtype: dict | None = None,
    encoding: str = "utf-8-sig",
    delimiter: str = ",",
) -> pd.DataFrame:
    """
    CSV veya Excel dosyasini DataFrame olarak yukler.

    Standart ve alternatif kimlik sutunlarinin
    metin olarak okunmasini saglar.
    """

    if nrows is not None:
        if (
            isinstance(nrows, bool)
            or not isinstance(nrows, int)
            or nrows <= 0
        ):
            raise ValueError(
                "nrows must be a positive integer or None."
            )

    path = validate_file(file_path)
    extension = path.suffix.lower()

    if extension == ".xlsx":
        validate_excel_archive(path)

    try:
        if extension == ".csv":

            headers = pd.read_csv(
                path,
                nrows=0,
                encoding=encoding,
                sep=delimiter,
            )

            resolved_dtypes = resolve_retail_dtypes(
                headers.columns,
                dtype=dtype,
            )

            df = pd.read_csv(
                path,
                nrows=nrows,
                dtype=resolved_dtypes,
                encoding=encoding,
                sep=delimiter,
            )

        else:

            with pd.ExcelFile(
                path,
                engine="openpyxl",
            ) as workbook:

                headers = pd.read_excel(
                    workbook,
                    sheet_name=sheet_name,
                    nrows=0,
                )

                resolved_dtypes = resolve_retail_dtypes(
                    headers.columns,
                    dtype=dtype,
                )

                df = pd.read_excel(
                    workbook,
                    sheet_name=sheet_name,
                    nrows=nrows,
                    dtype=resolved_dtypes,
                )

    except pd.errors.EmptyDataError as exc:
        raise ValueError(
            "Dataset contains no readable data."
        ) from exc

    except (
        pd.errors.ParserError,
        UnicodeError,
        InvalidFileException,
        BadZipFile,
        ValueError,
        OSError,
    ) as exc:
        raise ValueError(
            f"Unable to read dataset: {exc}"
        ) from exc

    if df.empty:
        raise ValueError(
            "Dataset contains no rows."
        )

    return df
