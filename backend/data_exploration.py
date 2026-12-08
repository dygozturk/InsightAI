import pandas as pd
from pathlib import Path

from backend.analytics import (
    calculate_total_revenue,
    calculate_average_order_value,
    calculate_total_orders,
    get_top_selling_products,
    get_top_revenue_products,
    generate_sales_summary
)
from backend.data_pipeline import (
    run_cleaning_pipeline,
    generate_cleaning_summary
)
from backend.report_generator import (
    save_quality_report,
    create_report_metadata
)
from backend.data_quality import (
    classify_transactions,
    get_missing_values,
    get_duplicate_count,
    generate_quality_summary
)

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "raw" / "online_retail_II.xlsx"


def main():
    print("InsightAI - Veri Kesfi")
    print(f"Pandas surumu: {pd.__version__}")

    if not DATA_PATH.exists():
        print(f"HATA: Veri dosyasi bulunamadi: {DATA_PATH}")
        return

    print("Excel dosyasi bulundu!")

    excel_file = pd.ExcelFile(DATA_PATH)
    print("Excel calisma sayfalari:")
    for sheet in excel_file.sheet_names:
        print(f"- {sheet}")

    print("\n--- ILK 5 SATIR ---")
    df = pd.read_excel(
        excel_file,
        sheet_name="Year 2009-2010",
        nrows=5
    )
    print(df.to_string(index=False))

    print("\n--- SUTUN ISIMLERI ---")
    print(df.columns.tolist())

    print("\n--- VERI TIPLERI ---")
    print(df.dtypes)
    print("\n--- ILK 1000 SATIR: VERI KALITESI ---")
    sample_df = pd.read_excel(
        excel_file,
        sheet_name="Year 2009-2010",
        nrows=1000,
        dtype={
            "Invoice": str,
            "StockCode": str,
            "Customer ID": str
        }
    )
    raw_df = sample_df.copy()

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

    sample_df = classify_transactions(sample_df)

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

    quality_summary = generate_quality_summary(sample_df)

    for metric, value in quality_summary.items():
        print(f"{metric}: {value}")
    

    print("\n--- VERI TEMIZLEME PIPELINE ---")

    cleaned_df = run_cleaning_pipeline(raw_df)

    print(f"Ham veri satir sayisi: {len(raw_df)}")
    print(f"Temizlenmis veri satir sayisi: {len(cleaned_df)}")

    print("\nTemizlenmis veri islem turleri:")
    print(cleaned_df["TransactionType"].value_counts())

    print("\nTemizlenmis veride eksik musteri sayisi:")
    print(cleaned_df["Customer ID"].isna().sum())

    print("\nTemizlenmis veride tekrar eden satir sayisi:")
    print(cleaned_df.duplicated().sum())

    print("\n--- VERI TEMIZLEME OZET RAPORU ---")

    cleaning_summary = generate_cleaning_summary(
        raw_df,
        cleaned_df
    )

    for metric, value in cleaning_summary.items():
        print(f"{metric}: {value}")

    print("\n--- JSON RAPORU OLUSTURULUYOR ---")

    metadata = create_report_metadata(
        source=DATA_PATH.name,
        report_type="data_quality",
        sample_size=len(raw_df)
    )

    report_data = {
        "metadata": metadata,
        "quality_metrics": quality_summary,
        "cleaning_metrics": cleaning_summary
    }

    # Satis analizi sonuclarini rapora ekle
    sales_summary = generate_sales_summary(cleaned_df)

    report_data["sales_metrics"] = sales_summary
    
    report_path = BASE_DIR / "reports" / "data_quality_report.json"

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



    total_revenue = calculate_total_revenue(cleaned_df)
    print(f"Toplam satis geliri: {total_revenue:,.2f}")
    
    average_order_value = calculate_average_order_value(cleaned_df)
    print(f"Ortalama siparis tutari (AOV): {average_order_value:,.2f}")
    
    total_orders = calculate_total_orders(cleaned_df)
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

    for record in sales_summary["monthly_revenue_growth"]:

        growth_rate = record["GrowthRate"]

        if growth_rate is None:
            print(f"{record['Month']}: N/A")
        else:
            print(
                f"{record['Month']}: "
                f"{growth_rate:+.2f}%"
            )

    print("\n--- EN COK SATILAN 10 URUN ---")
    top_products = get_top_selling_products(
        cleaned_df,
        top_n=10
    )

    print(top_products.to_string(index=False))

    # En yuksek gelir getiren 10 urun
    top_revenue_products = get_top_revenue_products(
        cleaned_df,
        top_n=10
    )

    print("\n--- TOP 10 REVENUE PRODUCTS ---")
    print(top_revenue_products.to_string(index=False))


if __name__ == "__main__":
    main()