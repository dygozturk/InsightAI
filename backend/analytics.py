import pandas as pd
import numpy as np

NON_PRODUCT_CODES = frozenset({
    "POST",
    "DOT",
    "M",
    "BANK CHARGES",
    "D",
    "C2",
})

def filter_product_records(
    df: pd.DataFrame
) -> pd.DataFrame:
    """
    Urun disi islem kodlarini filtreler.
    Orijinal DataFrame'i degistirmez.
    """

    if "StockCode" not in df.columns:
        raise ValueError(
            "Missing required column: StockCode"
        )

    normalized_codes = (
        df["StockCode"]
        .astype("string")
        .str.strip()
        .str.upper()
    )

    product_mask = (
        normalized_codes.notna()
        & normalized_codes.ne("")
        & ~normalized_codes.isin(NON_PRODUCT_CODES)
    )

    return df.loc[product_mask].copy()


def get_product_descriptions(
    df: pd.DataFrame
) -> pd.DataFrame:
    """
    Her urun kodu icin temsil edici bir
    urun aciklamasi belirler.
    """

    required_columns = ["StockCode", "Description"]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(
                f"Missing required column: {column}"
            )

    descriptions = df[
        ["StockCode", "Description"]
    ].copy()

    descriptions["Description"] = (
        descriptions["Description"]
        .astype("string")
        .str.strip()
    )

    descriptions["Description"] = (
        descriptions["Description"]
        .replace("", pd.NA)
    )

    product_descriptions = (
        descriptions
        .groupby("StockCode", as_index=False)
        ["Description"]
        .first()
    )

    return product_descriptions


def dataframe_to_records(df: pd.DataFrame) -> list[dict]:
    """
    DataFrame'i JSON uyumlu kayit listesine donusturur.
    Eksik degerleri None olarak temsil eder.
    Orijinal DataFrame'i degistirmez.
    """

    records_df = df.astype(object).where(
        pd.notna(df),
        None
    )

    return records_df.to_dict(orient="records")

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

    if (
        not isinstance(top_n, int)
        or isinstance(top_n, bool)
        or top_n <= 0
    ):
        raise ValueError("top_n pozitif bir sayi olmalidir.")

    product_df = filter_product_records(df)

    product_descriptions = get_product_descriptions(
        product_df
    )

    top_products = (
        product_df
        .groupby("StockCode", as_index=False)["Quantity"]
        .sum()
        .sort_values(by="Quantity", ascending=False)
        .head(top_n)
        .reset_index(drop=True)
    )

    top_products = top_products.merge(
        product_descriptions,
        on="StockCode",
        how="left"
    )

    return top_products[
        ["StockCode", "Description", "Quantity"]
    ]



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

    revenue_df = filter_product_records(df)

    product_descriptions = get_product_descriptions(
        revenue_df
    )

    revenue_df["Revenue"] = (
        revenue_df["Quantity"] * revenue_df["Price"]
    )

    top_products = (
        revenue_df
        .groupby("StockCode", as_index=False)["Revenue"]
        .sum()
        .sort_values(by="Revenue", ascending=False)
        .head(top_n)
        .reset_index(drop=True)
    )

    top_products["Revenue"] = (
        top_products["Revenue"].round(2)
    )

    top_products = top_products.merge(
        product_descriptions,
        on="StockCode",
        how="left"
    )

    return top_products[
        ["StockCode", "Description", "Revenue"]
    ]

def calculate_product_rankings(
    df: pd.DataFrame,
    top_n: int = 10
) -> dict[str, pd.DataFrame]:
    """
    Ortak urun hazirligi uzerinden miktar ve
    gelir bazli urun siralamalarini hesaplar.

    Orijinal DataFrame'i degistirmez.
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
                f"Missing required column: {column}"
            )

    if (
        not isinstance(top_n, int)
        or isinstance(top_n, bool)
        or top_n <= 0
    ):
        raise ValueError(
            "top_n must be greater than 0"
        )

    product_df = filter_product_records(df)

    product_descriptions = get_product_descriptions(
        product_df
    )

    product_df["Revenue"] = (
        product_df["Quantity"] * product_df["Price"]
    )

    product_metrics = (
        product_df
        .groupby("StockCode", as_index=False)
        .agg({
            "Quantity": "sum",
            "Revenue": "sum"
        })
    )

    top_selling = (
        product_metrics[["StockCode", "Quantity"]]
        .sort_values("Quantity", ascending=False)
        .head(top_n)
        .reset_index(drop=True)
    )

    top_revenue = (
        product_metrics[["StockCode", "Revenue"]]
        .sort_values("Revenue", ascending=False)
        .head(top_n)
        .reset_index(drop=True)
    )

    top_revenue["Revenue"] = (
        top_revenue["Revenue"].round(2)
    )

    top_selling = top_selling.merge(
        product_descriptions,
        on="StockCode",
        how="left"
    )

    top_revenue = top_revenue.merge(
        product_descriptions,
        on="StockCode",
        how="left"
    )

    return {
        "top_selling_products": top_selling[
            ["StockCode", "Description", "Quantity"]
        ],
        "top_revenue_products": top_revenue[
            ["StockCode", "Description", "Revenue"]
        ]
    }

def generate_sales_summary(
    df: pd.DataFrame,
    *,
    engine: str = "pandas",
) -> dict:
    """
    Temizlenmis satis verilerinden
    secilen analiz motoru ile
    ozet satis metriklerini olusturur.
    """

    from backend.analytics_engine import get_analytics_engine

    selected_engine = get_analytics_engine(engine)

    sales_metrics = selected_engine.sales_metrics(df)

    total_revenue = sales_metrics[
        "total_revenue"
    ]

    average_order_value = sales_metrics[
        "average_order_value"
    ]

    total_orders = sales_metrics[
        "total_orders"
    ]

    total_units_sold = sales_metrics[
        "total_units_sold"
    ]

    average_items_per_order = sales_metrics[
        "average_items_per_order"
    ]

    customer_metrics = calculate_customer_metrics(
        df,
        top_n=10,
        total_revenue=total_revenue
    )

    total_customers = customer_metrics[
        "total_customers"
    ]

    average_orders_per_customer = customer_metrics[
        "average_orders_per_customer"
    ]

    repeat_customers = customer_metrics[
        "repeat_customers"
    ]

    repeat_customer_rate = customer_metrics[
        "repeat_customer_rate"
    ]

    average_revenue_per_customer = customer_metrics[
        "average_revenue_per_customer"
    ]

    top_revenue_customers = customer_metrics[
        "top_revenue_customers"
    ]

    top_customer_revenue_share = customer_metrics[
        "top_customer_revenue_share"
    ]

    average_units_per_customer = customer_metrics[
        "average_units_per_customer"
    ]

    single_purchase_customers = customer_metrics[
        "single_purchase_customers"
    ]

    single_purchase_customer_rate = customer_metrics[
        "single_purchase_customer_rate"
    ]

    customer_data_coverage = customer_metrics[
        "customer_data_coverage"
    ]

    customer_revenue_coverage = customer_metrics[
        "customer_revenue_coverage"
    ]
    product_rankings = calculate_product_rankings(
        df,
        top_n=10
    )

    top_selling_products = product_rankings[
        "top_selling_products"
    ]

    top_revenue_products = product_rankings[
        "top_revenue_products"
    ]

    daily_metrics = calculate_daily_metrics(df)

    daily_revenue = daily_metrics[
        "daily_revenue"
    ]

    daily_orders = daily_metrics[
        "daily_orders"
    ]

    for daily_result in daily_metrics.values():

        daily_result["Date"] = (
            daily_result["Date"].dt.strftime("%Y-%m-%d")
        )

    time_series_coverage = calculate_time_series_coverage(df)

    monthly_metrics = calculate_monthly_metrics(
        df,
        partial_months=time_series_coverage[
            "partial_months"
        ]
    )

    monthly_revenue = monthly_metrics[
        "monthly_revenue"
    ]
    monthly_orders = monthly_metrics[
        "monthly_orders"
    ]
    monthly_aov = monthly_metrics[
        "monthly_aov"
    ]
    monthly_units_sold = monthly_metrics[
        "monthly_units_sold"
    ]
    monthly_revenue_growth = monthly_metrics[
        "monthly_revenue_growth"
    ]
    for monthly_result in monthly_metrics.values():

        monthly_result["Month"] = (
            monthly_result["Month"].astype(str)
        )


    summary = {
        "total_revenue": round(float(total_revenue), 2),
        "average_order_value": round(float(average_order_value), 2),
        "total_orders": int(total_orders),
        "top_selling_products": dataframe_to_records(top_selling_products),
        "top_revenue_products": dataframe_to_records(top_revenue_products),
        "total_units_sold": total_units_sold,
        "average_items_per_order": average_items_per_order,
        "total_customers": total_customers,
        "average_orders_per_customer": average_orders_per_customer,
        "repeat_customers": repeat_customers,
        "repeat_customer_rate": repeat_customer_rate,
        "average_revenue_per_customer": average_revenue_per_customer,
        "top_revenue_customers": dataframe_to_records(top_revenue_customers),
        "top_customer_revenue_share": top_customer_revenue_share,
        "average_units_per_customer": average_units_per_customer,
        "single_purchase_customers": single_purchase_customers,
        "single_purchase_customer_rate": single_purchase_customer_rate,
        "daily_revenue": dataframe_to_records(daily_revenue),
        "monthly_revenue": dataframe_to_records(monthly_revenue),
        "monthly_orders": dataframe_to_records(monthly_orders),
        "daily_orders": dataframe_to_records(daily_orders),
        "monthly_aov": dataframe_to_records(monthly_aov),
        "monthly_units_sold": dataframe_to_records(monthly_units_sold),
        "monthly_revenue_growth": dataframe_to_records(monthly_revenue_growth),
        "customer_data_coverage": customer_data_coverage,
        "customer_revenue_coverage": customer_revenue_coverage,
        "time_series_coverage": time_series_coverage,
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

def get_top_revenue_customers(
    df: pd.DataFrame,
    top_n: int = 10,
    *,
    round_result: bool=True
) -> pd.DataFrame:
    """
    En yuksek satis geliri saglayan
    musterileri siralar.
    """
    required_columns = ["Customer ID", "Quantity", "Price"]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(f"Missing required column: {column}")

    if (
        not isinstance(top_n, int)
        or isinstance(top_n, bool)
        or top_n <= 0
    ):
        raise ValueError("top_n must be greater than 0")

    known_customers_df = df.dropna(
        subset=["Customer ID"]
    ).copy()

    known_customers_df["Revenue"] = (
        known_customers_df["Quantity"] *
        known_customers_df["Price"]
    )

    customer_revenue = (
        known_customers_df
        .groupby("Customer ID", as_index=False)["Revenue"]
        .sum()
        .sort_values("Revenue", ascending=False)
        .head(top_n)
        .reset_index(drop=True)
    )

    if round_result:
        customer_revenue["Revenue"] = (
            customer_revenue["Revenue"].round(2)
        )

    return customer_revenue


def calculate_top_customer_revenue_share(
    df: pd.DataFrame,
    top_n: int = 10
) -> float:
    """
    En yuksek gelir getiren musterilerin
    toplam gelir icindeki yuzdelik payini hesaplar.
    """

    top_customers = get_top_revenue_customers(
        df,
        top_n=top_n,
        round_result=False
    )

    total_revenue = calculate_total_revenue(df)

    if total_revenue == 0:
        return 0.0

    top_customer_revenue = (
        top_customers["Revenue"].sum()
    )

    revenue_share = (
        top_customer_revenue / total_revenue
    ) * 100

    return round(float(revenue_share), 2)


def calculate_average_units_per_customer(
    df: pd.DataFrame
) -> float:
    """
    Kimligi bilinen musterilerin
    musteri basina ortalama satin aldigi
    urun adedini hesaplar.
    """

    total_customers = calculate_total_customers(df)

    known_customers_df = df.dropna(
        subset=["Customer ID"]
    )

    total_units = calculate_total_units_sold(
        known_customers_df
    )

    if total_customers == 0:
        return 0.0

    average_units = total_units / total_customers

    return round(float(average_units), 2)

def calculate_single_purchase_customers(
    df: pd.DataFrame
) -> int:
    """
    Yalnizca bir benzersiz siparis veren
    musterilerin sayisini hesaplar.
    """

    total_customers = calculate_total_customers(df)

    repeat_customers = calculate_repeat_customers(df)

    single_purchase_customers = (
        total_customers - repeat_customers
    )

    return int(single_purchase_customers)

def calculate_single_purchase_customer_rate(
    df: pd.DataFrame
) -> float:
    """
    Tek sefer alisveris yapan musterilerin
    toplam musteriler icindeki oranini hesaplar.
    """

    total_customers = calculate_total_customers(df)

    single_purchase_customers = (
        calculate_single_purchase_customers(df)
    )

    if total_customers == 0:
        return 0.0

    single_purchase_customer_rate = (
        single_purchase_customers / total_customers
    ) * 100

    return round(float(single_purchase_customer_rate), 2)

def calculate_customer_metrics(
    df: pd.DataFrame,
    top_n: int = 10,
    *,
    total_revenue: float | None = None
) -> dict:
    """
    Ortak musteri hazirligi uzerinden
    musteri analiz metriklerini hesaplar.

    Orijinal DataFrame'i degistirmez.
    """

    required_columns = [
        "Customer ID",
        "Invoice",
        "Quantity",
        "Price"
    ]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(
                f"Missing required column: {column}"
            )

    if (
        not isinstance(top_n, int)
        or isinstance(top_n, bool)
        or top_n <= 0
    ):
        raise ValueError(
            "top_n must be greater than 0"
        )

    known_customers_df = df.loc[
        df["Customer ID"].notna(),
        required_columns
    ].copy()

    known_customers_df["Revenue"] = (
        known_customers_df["Quantity"]
        * known_customers_df["Price"]
    )

    customer_metrics = (
        known_customers_df
        .groupby(
            "Customer ID",
            as_index=False,
            observed=True
        )
        .agg(
            Orders=("Invoice", "nunique"),
            Revenue=("Revenue", "sum"),
            Units=("Quantity", "sum")
        )
    )

    total_customers = len(customer_metrics)

    repeat_customers = int(
        (customer_metrics["Orders"] > 1).sum()
    )

    single_purchase_customers = (
        total_customers - repeat_customers
    )

    known_customer_orders = int(
        known_customers_df["Invoice"].nunique()
    )

    known_customer_revenue = float(
        known_customers_df["Revenue"].sum()
    )

    known_customer_units = int(
        known_customers_df["Quantity"].sum()
    )

    if total_revenue is None:

        total_revenue = calculate_total_revenue(df)

    top_revenue_customers = (
        customer_metrics[
            ["Customer ID", "Revenue"]
        ]
        .sort_values("Revenue", ascending=False)
        .head(top_n)
        .reset_index(drop=True)
    )

    top_customer_revenue = float(
        top_revenue_customers["Revenue"].sum()
    )

    top_revenue_customers["Revenue"] = (
        top_revenue_customers["Revenue"].round(2)
    )

    def safe_ratio(
        numerator,
        denominator,
        multiplier=1
    ) -> float:

        if denominator == 0:
            return 0.0

        return round(
            float(
                numerator / denominator * multiplier
            ),
            2
        )

    return {
        "total_customers": total_customers,

        "average_orders_per_customer": safe_ratio(
            known_customer_orders,
            total_customers
        ),

        "repeat_customers": repeat_customers,

        "repeat_customer_rate": safe_ratio(
            repeat_customers,
            total_customers,
            100
        ),

        "average_revenue_per_customer": safe_ratio(
            known_customer_revenue,
            total_customers
        ),

        "top_revenue_customers": top_revenue_customers,

        "top_customer_revenue_share": safe_ratio(
            top_customer_revenue,
            total_revenue,
            100
        ),

        "average_units_per_customer": safe_ratio(
            known_customer_units,
            total_customers
        ),

        "single_purchase_customers": (
            single_purchase_customers
        ),

        "single_purchase_customer_rate": safe_ratio(
            single_purchase_customers,
            total_customers,
            100
        ),

        "customer_data_coverage": safe_ratio(
            len(known_customers_df),
            len(df),
            100
        ),

        "customer_revenue_coverage": safe_ratio(
            known_customer_revenue,
            total_revenue,
            100
        )
    }

def calculate_daily_revenue(
    df: pd.DataFrame
) -> pd.DataFrame:
    """
    Gunluk toplam satis gelirlerini hesaplar.
    """
    required_columns = [
        "InvoiceDate",
        "Quantity",
        "Price"
    ]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(
                f"Missing required column: {column}"
            )

    daily_df = df.copy()

    daily_df["Date"] = pd.to_datetime(
        daily_df["InvoiceDate"]
    ).dt.normalize()

    daily_df["Revenue"] = (
        daily_df["Quantity"] * daily_df["Price"]
    )

    daily_revenue = (
        daily_df.groupby("Date", as_index=False)["Revenue"]
        .sum()
        .sort_values("Date")
        .reset_index(drop=True)
    )

    daily_revenue["Revenue"] = (
        daily_revenue["Revenue"].round(2)
    )

    return daily_revenue

def calculate_monthly_revenue(
    df: pd.DataFrame,
    *,
    round_result: bool = True
) -> pd.DataFrame:
    """
    Aylik toplam satis gelirlerini hesaplar.
    """
    required_columns = [
        "InvoiceDate",
        "Quantity",
        "Price"
    ]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(
                f"Missing required column: {column}"
            )

    monthly_df = df.copy()

    monthly_df["Month"] = pd.to_datetime(
        monthly_df["InvoiceDate"]
    ).dt.to_period("M")

    monthly_df["Revenue"] = (
        monthly_df["Quantity"] * monthly_df["Price"]
    )

    monthly_revenue = (
        monthly_df.groupby("Month", as_index=False)["Revenue"]
        .sum()
        .sort_values("Month")
        .reset_index(drop=True)
    )

    if round_result:
        monthly_revenue["Revenue"] = (
            monthly_revenue["Revenue"].round(2)
        )

    return monthly_revenue

def calculate_monthly_orders(
    df: pd.DataFrame
) -> pd.DataFrame:
    """
    Aylik benzersiz siparis sayilarini hesaplar.
    """

    required_columns = [
        "InvoiceDate",
        "Invoice"
    ]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(
                f"Missing required column: {column}"
            )

    monthly_df = df.copy()

    monthly_df["Month"] = pd.to_datetime(
        monthly_df["InvoiceDate"]
    ).dt.to_period("M")

    monthly_orders = (
        monthly_df.groupby("Month", as_index=False)["Invoice"]
        .nunique()
        .rename(columns={"Invoice": "Orders"})
        .sort_values("Month")
        .reset_index(drop=True)
    )

    return monthly_orders

def calculate_daily_orders(
    df: pd.DataFrame
) -> pd.DataFrame:
    """
    Gunluk benzersiz siparis sayilarini hesaplar.
    """

    required_columns = [
        "InvoiceDate",
        "Invoice"
    ]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(
                f"Missing required column: {column}"
            )

    daily_df = df.copy()

    daily_df["Date"] = pd.to_datetime(
        daily_df["InvoiceDate"]
    ).dt.normalize()

    daily_orders = (
        daily_df.groupby("Date", as_index=False)["Invoice"]
        .nunique()
        .rename(columns={"Invoice": "Orders"})
        .sort_values("Date")
        .reset_index(drop=True)
    )

    return daily_orders

def calculate_monthly_average_order_value(
    df: pd.DataFrame
) -> pd.DataFrame:
    """Aylik ortalama siparis degerlerini hesaplar."""

    monthly_revenue = calculate_monthly_revenue(
        df,
        round_result=False
    )

    monthly_orders = calculate_monthly_orders(df)

    monthly_aov = pd.merge(
        monthly_revenue,
        monthly_orders,
        on="Month",
        how="inner"
    )

    monthly_aov["AOV"] = (
        monthly_aov["Revenue"]
        / monthly_aov["Orders"].replace(0, float("nan"))
    ).fillna(0.0).round(2)

    return monthly_aov[["Month", "AOV"]]

def calculate_monthly_units_sold(
    df: pd.DataFrame
) -> pd.DataFrame:
    """Aylik toplam satilan urun adetlerini hesaplar."""

    required_columns = ["InvoiceDate", "Quantity"]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(
                f"Missing required column: {column}"
            )

    monthly_df = df.copy()

    monthly_df["Month"] = (
        pd.to_datetime(monthly_df["InvoiceDate"])
        .dt.to_period("M")
    )

    monthly_units = (
        monthly_df.groupby("Month", as_index=False)["Quantity"]
        .sum()
        .rename(columns={"Quantity": "Units"})
        .sort_values("Month")
        .reset_index(drop=True)
    )

    return monthly_units

def calculate_monthly_revenue_growth(
    df: pd.DataFrame
) -> pd.DataFrame:
    """Aydan aya gelir degisim oranini hesaplar."""

    monthly_growth = calculate_monthly_revenue(
        df,
        round_result=False
    )

    previous_revenue = monthly_growth["Revenue"].shift(1)

    previous_month = monthly_growth["Month"].shift(1)

    consecutive_month = (
        monthly_growth["Month"] == previous_month + 1
    )

    monthly_growth["GrowthRate"] = (
        (
            monthly_growth["Revenue"] - previous_revenue
        )
        / previous_revenue.replace(0, float("nan"))
        * 100
    ).where(consecutive_month).round(2)

    return monthly_growth[["Month", "GrowthRate"]]

def calculate_customer_data_coverage(
    df: pd.DataFrame
) -> float:
    """
    Musteri numarasi bulunan kayitlarin
    toplam kayitlar icindeki yuzdesini hesaplar.
    """

    if "Customer ID" not in df.columns:
        raise ValueError(
            "Missing required column: Customer ID"
        )

    total_rows = len(df)

    if total_rows == 0:
        return 0.0

    known_customer_rows = (
        df["Customer ID"].notna().sum()
    )

    coverage_rate = (
        known_customer_rows / total_rows
    ) * 100

    return round(float(coverage_rate), 2)

def calculate_customer_revenue_coverage(
    df: pd.DataFrame
) -> float:
    """
    Musteri numarasi bulunan kayitlarin
    toplam gelir icindeki yuzdesini hesaplar.
    """

    required_columns = [
        "Customer ID",
        "Quantity",
        "Price"
    ]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(
                f"Missing required column: {column}"
            )

    total_revenue = calculate_total_revenue(df)

    if total_revenue == 0:
        return 0.0

    known_customers_df = df.dropna(
        subset=["Customer ID"]
    )

    known_customer_revenue = calculate_total_revenue(
        known_customers_df
    )

    coverage_rate = (
        known_customer_revenue / total_revenue
    ) * 100

    return round(float(coverage_rate), 2)

def detect_missing_months(
    df: pd.DataFrame
) -> list[str]:
    """
    Veri setinin ilk ve son ayi arasindaki
    eksik aylari tespit eder.
    """

    if "InvoiceDate" not in df.columns:
        raise ValueError(
            "Missing required column: InvoiceDate"
        )

    dates = pd.to_datetime(
        df["InvoiceDate"]
    ).dropna()

    if dates.empty:
        return []

    observed_months = pd.PeriodIndex(
        dates.dt.to_period("M").unique(),
        freq="M"
    )

    expected_months = pd.period_range(
        start=observed_months.min(),
        end=observed_months.max(),
        freq="M"
    )

    missing_months = expected_months.difference(
        observed_months
    )

    return missing_months.astype(str).tolist()

def calculate_time_series_coverage(
    df: pd.DataFrame
) -> dict:
    """
    Veri setinin zaman serisi kapsamını
    ortak tarih hesaplamalarıyla analiz eder.

    Eksik ayları ve kısmi sınır aylarını belirler.
    Orijinal DataFrame'i değiştirmez.
    """

    if "InvoiceDate" not in df.columns:
        raise ValueError(
            "Missing required column: InvoiceDate"
        )

    dates = pd.to_datetime(
        df["InvoiceDate"]
    ).dropna()

    if dates.empty:

        return {
            "start_date": None,
            "end_date": None,
            "observed_months": 0,
            "expected_months": 0,
            "missing_month_count": 0,
            "missing_months": [],
            "monthly_coverage_rate": 0.0,
            "partial_month_count": 0,
            "partial_months": []
        }

    start_date = dates.min()

    end_date = dates.max()

    observed_months = pd.PeriodIndex(
        dates.dt.to_period("M").unique(),
        freq="M"
    )

    expected_months = pd.period_range(
        start=start_date.to_period("M"),
        end=end_date.to_period("M"),
        freq="M"
    )

    missing_months = (
        expected_months
        .difference(observed_months)
        .astype(str)
        .tolist()
    )

    partial_months = set()

    if not start_date.is_month_start:

        partial_months.add(
            str(start_date.to_period("M"))
        )

    if not end_date.is_month_end:

        partial_months.add(
            str(end_date.to_period("M"))
        )

    partial_months = sorted(partial_months)

    observed_month_count = len(observed_months)

    expected_month_count = len(expected_months)

    coverage_rate = round(
        observed_month_count
        / expected_month_count
        * 100,
        2
    )

    return {
        "start_date": start_date.strftime("%Y-%m-%d"),

        "end_date": end_date.strftime("%Y-%m-%d"),

        "observed_months": observed_month_count,

        "expected_months": expected_month_count,

        "missing_month_count": len(missing_months),

        "missing_months": missing_months,

        "monthly_coverage_rate": coverage_rate,

        "partial_month_count": len(partial_months),

        "partial_months": partial_months
    }

def detect_partial_boundary_months(
    df: pd.DataFrame
) -> list[str]:
    """
    Gozlemlenen tarih araliginin basinda ve
    sonunda kismi olabilecek aylari tespit eder.
    """

    if "InvoiceDate" not in df.columns:
        raise ValueError(
            "Missing required column: InvoiceDate"
        )

    dates = pd.to_datetime(
        df["InvoiceDate"]
    ).dropna()

    if dates.empty:
        return []

    start_date = dates.min()
    end_date = dates.max()

    partial_months = set()

    if not start_date.is_month_start:
        partial_months.add(
            str(start_date.to_period("M"))
        )

    if not end_date.is_month_end:
        partial_months.add(
            str(end_date.to_period("M"))
        )

    return sorted(partial_months)
def calculate_monthly_growth_reliability(
    df: pd.DataFrame
) -> pd.DataFrame:
    """Aylik gelir buyume oranlarinin karsilastirilabilirligini degerlendirir."""

    monthly_growth = calculate_monthly_revenue_growth(df)

    monthly_revenue = calculate_monthly_revenue(
        df,
        round_result=False
    )

    partial_months = set(
        detect_partial_boundary_months(df)
    )

    previous_month = monthly_growth["Month"].shift(1)
    previous_revenue = monthly_revenue["Revenue"].shift(1)

    consecutive_month = (
        monthly_growth["Month"] == previous_month + 1
    )

    current_partial = (
        monthly_growth["Month"]
        .astype(str)
        .isin(partial_months)
    )

    previous_partial = (
        previous_month
        .astype(str)
        .isin(partial_months)
    )

    monthly_growth["GrowthStatus"] = np.select(
        [
            previous_month.isna(),
            ~consecutive_month,
            previous_revenue.eq(0),
            current_partial | previous_partial
        ],
        [
            "no_previous_month",
            "missing_previous_month",
            "zero_previous_revenue",
            "partial_period"
        ],
        default="comparable"
    )

    monthly_growth["IsComparable"] = (
        monthly_growth["GrowthStatus"] == "comparable"
    )

    return monthly_growth[
        [
            "Month",
            "GrowthRate",
            "GrowthStatus",
            "IsComparable"
        ]
    ]

def calculate_monthly_metrics(
    df: pd.DataFrame,
    *,
    partial_months: list[str] | None = None
) -> dict[str, pd.DataFrame]:
    """
    Ortak aylik gruplama uzerinden zaman serisi
    metriklerini hesaplar.

    Orijinal DataFrame'i degistirmez.
    """

    required_columns = [
        "InvoiceDate",
        "Invoice",
        "Quantity",
        "Price"
    ]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(
                f"Missing required column: {column}"
            )

    monthly_df = df[required_columns].copy()

    monthly_df["Month"] = (
        pd.to_datetime(monthly_df["InvoiceDate"])
        .dt.to_period("M")
    )

    monthly_df["Revenue"] = (
        monthly_df["Quantity"]
        * monthly_df["Price"]
    )

    monthly_metrics = (
        monthly_df
        .groupby("Month", as_index=False)
        .agg(
            Revenue=("Revenue", "sum"),
            Orders=("Invoice", "nunique"),
            Units=("Quantity", "sum")
        )
        .sort_values("Month")
        .reset_index(drop=True)
    )

    monthly_metrics["AOV"] = (
        monthly_metrics["Revenue"]
        / monthly_metrics["Orders"].replace(
            0, float("nan")
        )
    ).fillna(0.0).round(2)

    previous_revenue = (
        monthly_metrics["Revenue"].shift(1)
    )

    previous_month = (
        monthly_metrics["Month"].shift(1)
    )

    consecutive_month = (
        monthly_metrics["Month"]
        == previous_month + 1
    )

    monthly_metrics["GrowthRate"] = (
        (
            monthly_metrics["Revenue"]
            - previous_revenue
        )
        / previous_revenue.replace(
            0, float("nan")
        )
        * 100
    ).where(consecutive_month).round(2)

    if partial_months is None:

        partial_months = detect_partial_boundary_months(
            df
        )

    partial_months = set(partial_months)

    current_partial = (
        monthly_metrics["Month"]
        .astype(str)
        .isin(partial_months)
    )

    previous_partial = (
        previous_month
        .astype(str)
        .isin(partial_months)
    )

    monthly_metrics["GrowthStatus"] = np.select(
        [
            previous_month.isna(),
            ~consecutive_month,
            previous_revenue.eq(0),
            current_partial | previous_partial
        ],
        [
            "no_previous_month",
            "missing_previous_month",
            "zero_previous_revenue",
            "partial_period"
        ],
        default="comparable"
    )

    monthly_metrics["IsComparable"] = (
        monthly_metrics["GrowthStatus"]
        == "comparable"
    )

    monthly_metrics["Revenue"] = (
        monthly_metrics["Revenue"].round(2)
    )

    return {
        "monthly_revenue": monthly_metrics[
            ["Month", "Revenue"]
        ].copy(),

        "monthly_orders": monthly_metrics[
            ["Month", "Orders"]
        ].copy(),

        "monthly_units_sold": monthly_metrics[
            ["Month", "Units"]
        ].copy(),

        "monthly_aov": monthly_metrics[
            ["Month", "AOV"]
        ].copy(),

        "monthly_revenue_growth": monthly_metrics[
            [
                "Month",
                "GrowthRate",
                "GrowthStatus",
                "IsComparable"
            ]
        ].copy()
    }

def calculate_daily_metrics(
    df: pd.DataFrame
) -> dict[str, pd.DataFrame]:
    """
    Ortak gunluk gruplama uzerinden
    gelir ve siparis metriklerini hesaplar.

    Orijinal DataFrame'i degistirmez.
    """

    required_columns = [
        "InvoiceDate",
        "Invoice",
        "Quantity",
        "Price"
    ]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(
                f"Missing required column: {column}"
            )

    daily_df = df[required_columns].copy()

    daily_df["Date"] = (
        pd.to_datetime(daily_df["InvoiceDate"])
        .dt.normalize()
    )

    daily_df["Revenue"] = (
        daily_df["Quantity"]
        * daily_df["Price"]
    )

    daily_metrics = (
        daily_df
        .groupby("Date", as_index=False)
        .agg(
            Revenue=("Revenue", "sum"),
            Orders=("Invoice", "nunique")
        )
        .sort_values("Date")
        .reset_index(drop=True)
    )

    daily_metrics["Revenue"] = (
        daily_metrics["Revenue"].round(2)
    )

    return {
        "daily_revenue": daily_metrics[
            ["Date", "Revenue"]
        ].copy(),

        "daily_orders": daily_metrics[
            ["Date", "Orders"]
        ].copy()
    }

def calculate_sales_metrics(
    df: pd.DataFrame
) -> dict[str, int | float]:
    """
    Temel satis metriklerini ortak
    hesaplamalar uzerinden olusturur.

    Tekrar eden hesaplamalari engeller.
    Orijinal DataFrame'i degistirmez.
    """

    required_columns = [
        "Invoice",
        "Quantity",
        "Price"
    ]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(
                f"Missing required column: {column}"
            )

    total_revenue = calculate_total_revenue(df)

    total_orders = calculate_total_orders(df)

    total_units_sold = calculate_total_units_sold(df)

    if total_orders == 0:

        average_order_value = 0.0

        average_items_per_order = 0.0

    else:

        average_order_value = (
            total_revenue / total_orders
        )

        average_items_per_order = round(
            total_units_sold / total_orders,
            2
        )

    return {
        "total_revenue": total_revenue,

        "total_orders": total_orders,

        "total_units_sold": total_units_sold,

        "average_order_value": average_order_value,

        "average_items_per_order": average_items_per_order
    }
