import argparse
from pathlib import Path
from time import perf_counter

import pandas as pd

from backend.analysis_service import (
    analyze_dataframe_detailed,
)

from backend.data_loader import (
    RETAIL_DTYPES,
    load_dataset,
)

from backend.data_quality import (
    get_missing_values,
    get_duplicate_count,
    generate_quality_summary,
)

from backend.report_generator import save_quality_report


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "raw" / "online_retail_II.xlsx"



def main(
    sample_size=1000,
    *,
    engine: str = "pandas",
):
    start_time = perf_counter()

    print("InsightAI - Veri Kesfi")
    print(
        f"Calisma modu: "
        f"{'Full Dataset' if sample_size is None else f'Sample ({sample_size:,} rows)'}"
    )
    print(f"Pandas surumu: {pd.__version__}")
    print(f"Analiz motoru: {engine}")

    if not DATA_PATH.exists():
        print(f"HATA: Veri dosyasi bulunamadi: {DATA_PATH}")
        return

    print("Excel dosyasi bulundu!")

    with pd.ExcelFile(DATA_PATH) as excel_file:
        print("Excel calisma sayfalari:")
        for sheet in excel_file.sheet_names:
            print(f"- {sheet}")

    print("\n--- ILK 5 SATIR ---")
    df = load_dataset(
        file_path=DATA_PATH,
        sheet_name="Year 2009-2010",
        nrows=5,
        dtype=RETAIL_DTYPES,
    )
    print(df.to_string(index=False))

    print("\n--- SUTUN ISIMLERI ---")
    print(df.columns.tolist())

    print("\n--- VERI TIPLERI ---")
    print(df.dtypes)

    print("\n--- VERI YUKLEME VE KALITE ANALIZI ---")
    load_start_time = perf_counter()

    sample_df = load_dataset(
        file_path=DATA_PATH,
        sheet_name="Year 2009-2010",
        nrows=sample_size,
        dtype=RETAIL_DTYPES,
    )

    load_duration = perf_counter() - load_start_time
    print(f"Veri yukleme suresi: {load_duration:.2f} saniye")
    print(f"Yuklenen kayit sayisi: {len(sample_df):,}")

    print("\n--- VERI DOGRULAMA ---")

    analysis_result = analyze_dataframe_detailed(
        sample_df,
        source=DATA_PATH.name,
        engine=engine,
    )

    sample_df = analysis_result.validated_df

    validation_duration = (
        analysis_result.validation_duration
    )

    print("Veri dogrulama basarili!")
    print(f"Dogrulanan kayit sayisi: {len(sample_df):,}")
    print(f"Veri dogrulama suresi: {validation_duration:.2f} saniye")

    raw_df = analysis_result.validated_df

    print(f"Satir sayisi: {sample_df.shape[0]}")
    print(f"Sutun sayisi: {sample_df.shape[1]}")

    print("\nEksik deger sayilari:")
    print(get_missing_values(sample_df))

    print("\nTekrarlanan satir sayisi:")
    print(get_duplicate_count(sample_df))

    print("\nNegatif veya sifir miktarli kayit sayisi:")
    print((sample_df["Quantity"] <= 0).sum())

    print("\nNegatif veya sifir fiyatli kayit sayisi:")
    print((sample_df["Price"] <= 0).sum())

    print("\n--- NEGATIF VEYA SIFIR MIKTARLI KAYITLAR ---")
    invalid_quantity = sample_df[sample_df["Quantity"] <= 0]
    print(invalid_quantity.head(10).to_string(index=False))

    print("\n--- NEGATIF VEYA SIFIR FIYATLI KAYITLAR ---")
    invalid_price = sample_df[sample_df["Price"] <= 0]
    print(invalid_price.head(10).to_string(index=False))

    print("\n--- MUSTERI NUMARASI EKSIK KAYITLAR ---")
    missing_customers = sample_df[sample_df["Customer ID"].isna()]
    print(missing_customers.head(10).to_string(index=False))

    print("\n--- IPTAL ISLEMI ANALIZI ---")

    sample_df = analysis_result.classified_df

    cancelled_count = sample_df["IsCancelled"].sum()
    negative_quantity_count = (sample_df["Quantity"] < 0).sum()

    print(f"Iptal olarak isaretlenen satir sayisi: {cancelled_count}")
    print(f"Negatif miktarli satir sayisi: {negative_quantity_count}")

    print("\nIptal olarak isaretlenen ilk 5 satir:")
    print(
        sample_df.loc[
            sample_df["IsCancelled"],
            ["Invoice", "Quantity", "Price", "IsCancelled"]
        ].head(5).to_string(index=False)
    )

    print("\nC ile baslamayan negatif miktarli satir sayisi:")
    print(
        ((sample_df["Quantity"] < 0) & ~sample_df["IsCancelled"]).sum()
    )

    print("\n--- HAM VERI KALITESI OZETI ---")

    raw_quality_summary = generate_quality_summary(raw_df)

    for metric, value in raw_quality_summary.items():
        print(f"{metric}: {value}")

    print("\n--- ISLEM TURU SINIFLANDIRMASI ---")

    print(sample_df["TransactionType"].value_counts())

    print("\nIslem turune gore ornekler:")
    print(
        sample_df.groupby("TransactionType")[["Quantity", "Price"]]
        .agg(["count", "mean"])
    )

    print("\n--- OTOMATIK VERI KALITESI OZETI ---")

    quality_summary = analysis_result.report["quality_metrics"]

    for metric, value in quality_summary.items():
        print(f"{metric}: {value}")


    print("\n--- VERI TEMIZLEME PIPELINE ---")

    cleaned_df = analysis_result.cleaned_df

    print(f"Ham veri satir sayisi: {len(raw_df)}")
    print(f"Temizlenmis veri satir sayisi: {len(cleaned_df)}")

    print("\nTemizlenmis veri islem turleri:")
    print(cleaned_df["TransactionType"].value_counts())

    print("\nTemizlenmis veride eksik musteri sayisi:")
    print(cleaned_df["Customer ID"].isna().sum())

    print("\nTemizlenmis veride tekrar eden satir sayisi:")
    print(cleaned_df.duplicated().sum())

    print("\n--- VERI TEMIZLEME OZET RAPORU ---")

    cleaning_summary = analysis_result.report["cleaning_metrics"]

    for metric, value in cleaning_summary.items():
        print(f"{metric}: {value}")

    print("\n--- JSON RAPORU OLUSTURULUYOR ---")

    report_data = analysis_result.report

    sales_summary = report_data["sales_metrics"]

    analytics_duration = analysis_result.analytics_duration

    print(
        f"Analiz motoru calisma suresi: "
        f"{analytics_duration:.2f} saniye"
    )

    if sample_size is None:
        report_filename = "data_quality_report_full.json"
    elif sample_size == 1000:
        report_filename = "data_quality_report.json"
    else:
        report_filename = (
            f"data_quality_report_{sample_size}.json"
        )

    report_path = BASE_DIR / "reports" / report_filename

    saved_path = save_quality_report(
        report_data,
        report_path
    )

    print(f"Rapor basariyla kaydedildi: {saved_path}")


    print("\n--- SATIS ANALITIGI ---")

    print(
        f"Toplam satilan urun adedi: "
        f"{sales_summary['total_units_sold']:,}"
    )

    print(
        f"Siparis basina ortalama urun adedi: "
        f"{sales_summary['average_items_per_order']:,.2f}"
    )



    total_revenue = sales_summary["total_revenue"]
    print(f"Toplam satis geliri: {total_revenue:,.2f}")

    average_order_value = sales_summary["average_order_value"]
    print(f"Ortalama siparis tutari (AOV): {average_order_value:,.2f}")

    total_orders = sales_summary["total_orders"]
    print(f"Toplam benzersiz siparis sayisi: {total_orders}")

    print(
        f"Toplam benzersiz musteri sayisi: "
        f"{sales_summary['total_customers']:,}"
    )

    print(
        f"Musteri basina ortalama siparis sayisi: "
        f"{sales_summary['average_orders_per_customer']:,.2f}"
    )

    print(
        f"Tekrar alisveris yapan musteri sayisi: "
        f"{sales_summary['repeat_customers']:,}"
    )

    print(
        f"Tekrar alisveris yapan musteri orani: "
        f"{sales_summary['repeat_customer_rate']:,.2f}%"
    )

    print(
        f"Musteri basina ortalama gelir: "
        f"{sales_summary['average_revenue_per_customer']:,.2f}"
    )

    print("\nEn cok gelir getiren 10 musteri:")

    for rank, customer in enumerate(
        sales_summary["top_revenue_customers"],
        start=1
    ):
        print(
            f"{rank}. "
            f"Musteri ID: {customer['Customer ID']} | "
            f"Gelir: {customer['Revenue']:,.2f}"
        )

    print(
        f"En cok gelir getiren 10 musterinin gelir payi: "
        f"{sales_summary['top_customer_revenue_share']:,.2f}%"
    )

    print(
        f"Musteri basina ortalama urun adedi: "
        f"{sales_summary['average_units_per_customer']:,.2f}"
    )

    print(
        f"Tek sefer alisveris yapan musteri sayisi: "
        f"{sales_summary['single_purchase_customers']:,}"
    )

    print(
        f"Tek sefer alisveris yapan musteri orani: "
        f"{sales_summary['single_purchase_customer_rate']:,.2f}%"
    )

    print("\n--- DAILY REVENUE ---")

    for daily_record in sales_summary["daily_revenue"]:
        print(
            f"{daily_record['Date']}: "
            f"{daily_record['Revenue']:,.2f}"
        )

    print("\n--- MONTHLY REVENUE ---")

    for monthly_record in sales_summary["monthly_revenue"]:
        print(
            f"{monthly_record['Month']}: "
            f"{monthly_record['Revenue']:,.2f}"
        )

    print("\n--- MONTHLY ORDERS ---")

    for monthly_record in sales_summary["monthly_orders"]:
        print(
            f"{monthly_record['Month']}: "
            f"{monthly_record['Orders']:,}"
        )

    print("\n--- DAILY ORDERS ---")

    for record in sales_summary["daily_orders"]:
        print(
            f"{record['Date']}: "
            f"{record['Orders']:,}"
        )

    print("\n--- MONTHLY AOV ---")

    for record in sales_summary["monthly_aov"]:
        print(
            f"{record['Month']}: "
            f"{record['AOV']:,.2f}"
        )

    print("\n--- MONTHLY UNITS SOLD ---")

    for record in sales_summary["monthly_units_sold"]:
        print(
            f"{record['Month']}: "
            f"{record['Units']:,}"
        )

    print("\n--- MONTHLY REVENUE GROWTH ---")
    growth_status_labels = {
        "no_previous_month": "No previous month",
        "missing_previous_month": "Missing previous month",
        "zero_previous_revenue": "Zero previous revenue",
        "partial_period": "Potentially partial period",
        "comparable": "Comparable"
    }

    for record in sales_summary["monthly_revenue_growth"]:
        month = record["Month"]
        growth_rate = record["GrowthRate"]
        growth_status = record["GrowthStatus"]
        is_comparable = record["IsComparable"]

        growth_text = (
            "N/A"
            if growth_rate is None
            else f"{growth_rate:.2f}%"
        )

        status_text = growth_status_labels[growth_status]

        comparable_text = (
            "Yes" if is_comparable else "No"
        )

        print(
            f"{month}: {growth_text} | "
            f"Status: {status_text} | "
            f"Comparable: {comparable_text}"
        )

    print("\n--- CUSTOMER DATA COVERAGE ---")

    print(
        f"Customer Data Coverage: "
        f"{sales_summary['customer_data_coverage']:.2f}%"
    )

    print(
        f"Customer Revenue Coverage: "
        f"{sales_summary['customer_revenue_coverage']:.2f}%"
    )

    print("\n--- TIME SERIES COVERAGE ---")

    coverage = sales_summary["time_series_coverage"]

    print(f"Start Date: {coverage['start_date']}")
    print(f"End Date: {coverage['end_date']}")

    print(
        f"Observed Months: "
        f"{coverage['observed_months']}"
    )

    print(
        f"Expected Months: "
        f"{coverage['expected_months']}"
    )

    print(
        f"Missing Month Count: "
        f"{coverage['missing_month_count']}"
    )

    missing_months_text = (
        ", ".join(coverage["missing_months"])
        or "None"
    )

    print(f"Missing Months: {missing_months_text}")

    print(
        f"Monthly Coverage Rate: "
        f"{coverage['monthly_coverage_rate']:.2f}%"
    )
    print(
        f"Partial Month Count: "
        f"{coverage['partial_month_count']}"
    )

    partial_months_text = (
        ", ".join(coverage["partial_months"])
        or "None"
    )

    print(f"Partial Months: {partial_months_text}")

    top_products = pd.DataFrame(
        sales_summary["top_selling_products"],
        columns=[
            "StockCode",
            "Description",
            "Quantity"
        ]
    )
    print(top_products.to_string(index=False))

    # En yuksek gelir getiren 10 urun
    top_revenue_products = pd.DataFrame(
        sales_summary["top_revenue_products"],
        columns=["StockCode", "Description", "Revenue"]
    )

    print("\n--- TOP 10 REVENUE PRODUCTS ---")
    print(top_revenue_products.to_string(index=False))



    total_duration = perf_counter() - start_time

    print("\n--- PERFORMANCE SUMMARY ---")

    print(f"Data loading: {load_duration:.2f} seconds")

    print(
        f"Validation: "
        f"{analysis_result.validation_duration:.2f} seconds"
    )

    print(
        f"Classification: "
        f"{analysis_result.classification_duration:.2f} seconds"
    )

    print(
        f"Data quality: "
        f"{analysis_result.quality_duration:.2f} seconds"
    )

    print(
        f"Cleaning: "
        f"{analysis_result.cleaning_duration:.2f} seconds"
    )

    print(f"Analytics: {analytics_duration:.2f} seconds")

    print(
        f"Analysis service: "
        f"{analysis_result.total_duration:.2f} seconds"
    )

    print(f"Total execution: {total_duration:.2f} seconds")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="InsightAI Data Analysis Engine"
    )

    mode = parser.add_mutually_exclusive_group()

    mode.add_argument(
        "--sample-size",
        type=int,
        default=1000,
        help="Number of rows to analyze"
    )

    mode.add_argument(
        "--full",
        action="store_true",
        help="Analyze the entire worksheet"
    )

    parser.add_argument(
        "--engine",
        choices=["pandas", "duckdb"],
        default="pandas",
        help="Analytics engine to use",
    )

    args = parser.parse_args()

    if args.sample_size <= 0:
        parser.error("--sample-size must be greater than zero")

    sample_size = None if args.full else args.sample_size

    main(
        sample_size=sample_size,
        engine=args.engine,
    )
