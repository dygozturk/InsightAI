
import pandas as pd


RETAIL_COLUMN_ALIASES = {
    "Invoice": (
        "Invoice",
        "InvoiceNo",
        "Invoice No",
        "OrderID",
        "Order ID",
        "Sipariş No",
        "Fatura No",
    ),
    "StockCode": (
        "StockCode",
        "Stock Code",
        "ProductCode",
        "Product Code",
        "ProductID",
        "Product ID",
        "SKU",
        "Ürün Kodu",
    ),
    "Description": (
        "Description",
        "ProductName",
        "Product Name",
        "Product Description",
        "Ürün Adı",
        "Açıklama",
    ),
    "Quantity": (
        "Quantity",
        "Qty",
        "Units",
        "Adet",
        "Miktar",
    ),
    "InvoiceDate": (
        "InvoiceDate",
        "Invoice Date",
        "OrderDate",
        "Order Date",
        "Sipariş Tarihi",
        "Fatura Tarihi",
    ),
    "Price": (
        "Price",
        "UnitPrice",
        "Unit Price",
        "Birim Fiyat",
    ),
    "Customer ID": (
        "Customer ID",
        "CustomerID",
        "CustomerCode",
        "Customer Code",
        "Müşteri No",
        "Müşteri Kodu",
    ),
    "Country": (
        "Country",
        "CountryName",
        "Country Name",
        "Ülke",
    ),
}


def normalize_mapping_key(column: str) -> str:
    """Sutun isimlerini esleme icin standartlastirir."""

    return " ".join(column.split()).casefold()


def build_alias_lookup() -> dict[str, str]:
    """Alternatif sutun isimleri icin arama sozlugu olusturur."""

    lookup = {}

    for canonical_name, aliases in RETAIL_COLUMN_ALIASES.items():
        for alias in aliases:
            key = normalize_mapping_key(alias)

            if key in lookup and lookup[key] != canonical_name:
                raise ValueError(
                    f"Conflicting schema alias: {alias}"
                )

            lookup[key] = canonical_name

    return lookup


def map_retail_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Alternatif sutun isimlerini standart e-ticaret
    semasina esler.

    Bilinmeyen sutunlari korur.
    Orijinal DataFrame'i degistirmez.
    Celiskili eslemeleri reddeder.
    """

    if not isinstance(df, pd.DataFrame):
        raise TypeError(
            "Input must be a pandas DataFrame."
        )

    lookup = build_alias_lookup()

    mapped_columns = []
    seen_columns = set()

    for column in df.columns:
        if not isinstance(column, str):
            raise ValueError(
                "Column names must be strings."
            )

        cleaned_name = " ".join(column.split())

        if not cleaned_name:
            raise ValueError(
                "Column names cannot be empty."
            )

        mapped_name = lookup.get(
            normalize_mapping_key(cleaned_name),
            cleaned_name,
        )

        mapped_key = normalize_mapping_key(mapped_name)

        if mapped_key in seen_columns:
            raise ValueError(
                "Duplicate column names detected "
                f"after schema mapping: {mapped_name}"
            )

        seen_columns.add(mapped_key)
        mapped_columns.append(mapped_name)

    result = df.copy()
    result.columns = mapped_columns

    return result
