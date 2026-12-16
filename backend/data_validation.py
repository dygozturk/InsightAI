
import numpy as np
import pandas as pd

from backend.schema_mapping import map_retail_columns

REQUIRED_RETAIL_COLUMNS = (
    "Invoice",
    "StockCode",
    "Description",
    "Quantity",
    "InvoiceDate",
    "Price",
    "Customer ID",
    "Country",
)

NUMERIC_COLUMNS = ("Quantity", "Price")

TEXT_COLUMNS = (
    "Invoice",
    "StockCode",
    "Description",
    "Customer ID",
    "Country",
)

REQUIRED_VALUE_COLUMNS = (
    "Invoice",
    "StockCode",
    "Quantity",
    "Price",
    "InvoiceDate",
)


def normalize_column_names(
    df: pd.DataFrame,
) -> pd.DataFrame:
    """Sutun isimlerini standartlastirir."""

    result = df.copy()

    canonical_names = {
        column.casefold(): column
        for column in REQUIRED_RETAIL_COLUMNS
    }

    normalized_columns = []

    for column in result.columns:
        if not isinstance(column, str):
            raise ValueError(
                "Column names must be strings."
            )

        cleaned_name = " ".join(column.split())

        if not cleaned_name:
            raise ValueError(
                "Column names cannot be empty."
            )

        normalized_name = canonical_names.get(
            cleaned_name.casefold(),
            cleaned_name,
        )

        normalized_columns.append(normalized_name)

    if pd.Index(
        normalized_columns
    ).str.casefold().duplicated().any():
        raise ValueError(
            "Duplicate column names detected."
        )

    result.columns = normalized_columns

    return result


def validate_required_columns(
    df: pd.DataFrame,
) -> None:
    """Zorunlu sutunlarin varligini kontrol eder."""

    missing_columns = [
        column
        for column in REQUIRED_RETAIL_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            "Missing required columns: "
            + ", ".join(missing_columns)
        )



def validate_numeric_columns(
    df: pd.DataFrame,
) -> pd.DataFrame:
    """Sayisal sutunlari dogrular ve donusturur."""

    result = df.copy()

    for column in NUMERIC_COLUMNS:
        boolean_mask = result[column].map(
            lambda value: isinstance(value, (bool, np.bool_))
        )

        if boolean_mask.any():
            raise ValueError(
                f"Boolean values in {column}."
            )

        converted = pd.to_numeric(
            result[column],
            errors="coerce",
        )

        invalid_mask = (
            result[column].notna()
            & converted.isna()
        )

        if invalid_mask.any():
            raise ValueError(
                f"Invalid numeric values in {column}: "
                f"{int(invalid_mask.sum())}"
            )

        if converted.isin(
            [np.inf, -np.inf]
        ).any():
            raise ValueError(
                f"Infinite values in {column}."
            )

        if column == "Quantity":
            fractional_mask = (
                converted.notna()
                & (converted % 1 != 0)
            )

            if fractional_mask.any():
                raise ValueError(
                    "Fractional values in Quantity."
                )

        result[column] = converted

    return result



def validate_date_column(
    df: pd.DataFrame,
) -> pd.DataFrame:
    """Fatura tarihlerini dogrular."""

    result = df.copy()

    numeric_mask = result["InvoiceDate"].map(
        lambda value: isinstance(
            value,
            (int, float, np.integer, np.floating, bool, np.bool_)
        ) and pd.notna(value)
    )

    if numeric_mask.any():
        raise ValueError(
            "Numeric values in InvoiceDate."
        )

    try:
        converted = pd.to_datetime(
            result["InvoiceDate"],
            errors="coerce",
            format="mixed",
        )
    except (ValueError, TypeError) as exc:
        raise ValueError(
            "Invalid or incompatible dates in InvoiceDate."
        ) from exc

    if isinstance(converted.dtype, pd.DatetimeTZDtype):
        raise ValueError(
            "Timezone-aware dates in InvoiceDate."
        )

    if not pd.api.types.is_datetime64_any_dtype(
        converted
    ):
        raise ValueError(
            "Incompatible date types in InvoiceDate."
        )

    invalid_mask = (
        result["InvoiceDate"].notna()
        & converted.isna()
    )

    if invalid_mask.any():
        raise ValueError(
            "Invalid dates in InvoiceDate: "
            f"{int(invalid_mask.sum())}"
        )

    result["InvoiceDate"] = converted

    return result



def normalize_text_columns(
    df: pd.DataFrame,
) -> pd.DataFrame:
    """Metin sutunlarini standartlastirir."""

    result = df.copy()

    for column in TEXT_COLUMNS:
        result[column] = (
            result[column]
            .astype("string")
            .str.strip()
            .replace("", pd.NA)
        )

    return result


def validate_required_values(
    df: pd.DataFrame,
) -> None:
    """Kritik alanlardaki eksik degerleri kontrol eder."""

    for column in REQUIRED_VALUE_COLUMNS:
        missing_count = int(
            df[column].isna().sum()
        )

        if missing_count > 0:
            raise ValueError(
                f"Missing values in {column}: "
                f"{missing_count}"
            )


def validate_retail_dataset(
    df: pd.DataFrame,
) -> pd.DataFrame:
    """E-ticaret veri setinin dogrulama akisini calistirir."""

    if not isinstance(df, pd.DataFrame):
        raise TypeError(
            "Input must be a pandas DataFrame."
        )

    if df.empty:
        raise ValueError(
            "Dataset contains no rows."
        )

    result = map_retail_columns(df)

    validate_required_columns(result)

    result = normalize_text_columns(result)
    result = validate_numeric_columns(result)
    result = validate_date_column(result)

    validate_required_values(result)

    return result
