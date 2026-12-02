import pandas as pd


def calculate_total_revenue(df: pd.DataFrame) -> float:
    """
    Temizlenmis satis verilerinden toplam
    satis gelirini hesaplar.

    Revenue = Quantity * Price

    Orijinal DataFrame degistirilmez.
    """

    required_columns = ["Quantity", "Price"]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(
                f"Gerekli sutun bulunamadi: {column}"
            )

    total_revenue = (
        df["Quantity"] * df["Price"]
    ).sum()

    return float(total_revenue)


def calculate_average_order_value(df: pd.DataFrame) -> float:
    """
    Benzersiz siparis basina ortalama satis tutarini hesaplar.
    """

    required_columns = ["Invoice", "Quantity", "Price"]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(f"Eksik sutun: {column}")

    if df.empty:
        return 0.0

    total_revenue = calculate_total_revenue(df)

    total_orders = df["Invoice"].nunique()

    if total_orders == 0:
        return 0.0

    return float(total_revenue / total_orders)


def calculate_total_orders(df: pd.DataFrame) -> int:
    """
    Veri setindeki benzersiz siparis sayisini hesaplar.
    """

    if "Invoice" not in df.columns:
        raise ValueError("Invoice sutunu bulunamadi.")

    return int(df["Invoice"].nunique())


def get_top_selling_products(
    df: pd.DataFrame,
    top_n: int = 10
) -> pd.DataFrame:
    """
    Toplam satilan miktara gore en cok
    satilan urunleri listeler.
    """

    required_columns = ["StockCode", "Description", "Quantity"]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(f"Eksik sutun: {column}")

    if top_n <= 0:
        raise ValueError("top_n pozitif bir sayi olmalidir.")

    top_products = (
        df.groupby(["StockCode", "Description"], dropna=False)["Quantity"]
        .sum()
        .reset_index()
        .sort_values(by="Quantity", ascending=False)
        .head(top_n)
    )

    return top_products


def get_top_revenue_products(
    df: pd.DataFrame,
    top_n: int = 10
) -> pd.DataFrame:
    """
    Urunleri toplam satis gelirine gore siralar.

    Quantity * Price = Revenue

    En yuksek gelir getiren ilk top_n urunu dondurur.
    """

    required_columns = [
        "StockCode",
        "Description",
        "Quantity",
        "Price"
    ]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(
                f"Eksik sutun: {column}"
            )

    if not isinstance(top_n, int) or isinstance(top_n, bool) or top_n <= 0:
        raise ValueError(
            "top_n pozitif bir tam sayi olmalidir."
        )

    revenue_df = df.copy()

    revenue_df["Revenue"] = (
        revenue_df["Quantity"] * revenue_df["Price"]
    )

    top_products = (
        revenue_df.groupby(
            ["StockCode", "Description"],
            as_index=False
        )["Revenue"]
        .sum()
        .sort_values(
            by="Revenue",
            ascending=False
        )
        .head(top_n)
        .reset_index(drop=True)
    )

    return top_products


def generate_sales_summary(df: pd.DataFrame) -> dict:
    """
    Temizlenmis satis verilerinden
    ozet satis metriklerini olusturur.
    """

    total_revenue = calculate_total_revenue(df)

    average_order_value = calculate_average_order_value(df)

    total_orders = calculate_total_orders(df)

    top_revenue_products = get_top_revenue_products(
        df,
        top_n=10
    )
    total_units_sold = calculate_total_units_sold(df)
    average_items_per_order = calculate_average_items_per_order(df)
    total_customers = calculate_total_customers(df)
    average_orders_per_customer = calculate_average_orders_per_customer(df)
    repeat_customers = calculate_repeat_customers(df)
    repeat_customer_rate = calculate_repeat_customer_rate(df)

    summary = {
        "total_revenue": round(float(total_revenue), 2),
        "average_order_value": round(float(average_order_value), 2),
        "total_orders": int(total_orders),
        "top_revenue_products": top_revenue_products.to_dict(
            orient="records"
        ),
        "total_units_sold": total_units_sold,
        "average_items_per_order": average_items_per_order,
        "total_customers": total_customers,
        "average_orders_per_customer": average_orders_per_customer,
        "repeat_customers": repeat_customers,
        "repeat_customer_rate": repeat_customer_rate
    }

    return summary

def calculate_total_units_sold(df: pd.DataFrame) -> int:

    required_columns = ["Quantity"]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(
                f"Missing required column: {column}"
            )

    total_units = df["Quantity"].sum()

    return int(total_units)

def calculate_average_items_per_order(df: pd.DataFrame) -> float:

    total_units = calculate_total_units_sold(df)

    total_orders = calculate_total_orders(df)

    if total_orders == 0:
        return 0.0

    average_items = total_units / total_orders

    return round(float(average_items), 2)


def calculate_total_customers(df: pd.DataFrame) -> int:

    if "Customer ID" not in df.columns:
        raise ValueError("Missing required column: Customer ID")

    total_customers = df["Customer ID"].nunique()

    return int(total_customers)

def calculate_average_orders_per_customer(
    df: pd.DataFrame
) -> float:

    total_customers = calculate_total_customers(df)

    known_customers_df = df.dropna(subset=["Customer ID"])

    total_orders = calculate_total_orders(known_customers_df)

    if total_customers == 0:
        return 0.0

    average_orders = total_orders / total_customers

    return round(float(average_orders), 2)

def calculate_repeat_customers(df: pd.DataFrame) -> int:
    """
    Birden fazla benzersiz siparis veren
    musterilerin sayisini hesaplar.
    """

    required_columns = ["Customer ID", "Invoice"]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(f"Missing required column: {column}")

    known_customers_df = df.dropna(subset=["Customer ID"])

    orders_per_customer = (
        known_customers_df.groupby("Customer ID")["Invoice"].nunique()
    )

    repeat_customers = (orders_per_customer > 1).sum()

    return int(repeat_customers)

def calculate_repeat_customer_rate(df: pd.DataFrame) -> float:
    """
    Tekrar alisveris yapan musterilerin
    toplam musterilere oranini yuzdesel olarak hesaplar.
    """

    total_customers = calculate_total_customers(df)
    repeat_customers = calculate_repeat_customers(df)

    if total_customers == 0:
        return 0.0

    repeat_customer_rate = (
        repeat_customers / total_customers
    ) * 100

    return round(float(repeat_customer_rate), 2)

def calculate_average_revenue_per_customer(
    df: pd.DataFrame
) -> float:
    """
    Kimligi bilinen musterilerden elde edilen
    musteri basina ortalama satis gelirini hesaplar.
    """

    total_customers = calculate_total_customers(df)

    known_customers_df = df.dropna(
        subset=["Customer ID"]
    )

    total_revenue = calculate_total_revenue(
        known_customers_df
    )

    if total_customers == 0:
        return 0.0

    average_revenue = total_revenue / total_customers

    return round(float(average_revenue), 2)
