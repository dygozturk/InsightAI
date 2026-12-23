from pathlib import Path
from dataclasses import dataclass
from time import perf_counter

import pandas as pd

from backend.data_loader import (
    RETAIL_DTYPES,
    load_dataset,
)

from backend.data_validation import validate_retail_dataset

from backend.data_quality import (
    classify_transactions,
    generate_quality_summary,
)

from backend.data_pipeline import (
    clean_classified_transactions,
    generate_cleaning_summary,
)

from backend.analytics import generate_sales_summary

from backend.report_generator import create_report_metadata

@dataclass(eq=False)
class AnalysisResult:
    """
    Analiz surecinde olusturulan detayli sonuclari
    tek bir nesne icerisinde saklar.

    CLI gibi dahili uygulamalar tarafindan kullanilir.
    """

    validated_df: pd.DataFrame
    classified_df: pd.DataFrame
    cleaned_df: pd.DataFrame

    report: dict

    validation_duration: float
    classification_duration: float
    quality_duration: float
    cleaning_duration: float
    analytics_duration: float
    total_duration: float


def analyze_dataframe_detailed(
    df: pd.DataFrame,
    *,
    source: str = "dataframe",
    engine: str = "pandas",
) -> AnalysisResult:
    """
    Merkezi analiz akisini calistirir.

    DataFrame'leri, JSON uyumlu raporu ve
    asama bazli calisma surelerini dondurur.

    Orijinal DataFrame'i degistirmez.
    Terminal ciktisi veya fiziksel rapor olusturmaz.
    """

    total_start = perf_counter()

    # 1. Veri dogrulama
    start = perf_counter()

    validated_df = validate_retail_dataset(df)

    validation_duration = perf_counter() - start

    # 2. Islem siniflandirmasi
    start = perf_counter()

    classified_df = classify_transactions(validated_df)

    classification_duration = perf_counter() - start

    # 3. Veri kalitesi analizi
    start = perf_counter()

    quality_summary = generate_quality_summary(
        classified_df
    )

    quality_duration = perf_counter() - start

    # 4. Veri temizleme ve temizleme ozeti
    start = perf_counter()

    cleaned_df = clean_classified_transactions(
        classified_df
    )

    cleaning_summary = generate_cleaning_summary(
        validated_df,
        cleaned_df,
    )

    cleaning_duration = perf_counter() - start

    # 5. Satis analitigi
    start = perf_counter()

    sales_summary = generate_sales_summary(
        cleaned_df,
        engine=engine,
    )

    analytics_duration = perf_counter() - start

    # 6. Rapor metadata bilgileri
    metadata = create_report_metadata(
        source=source,
        report_type="data_quality",
        sample_size=len(validated_df),
    )

    # 7. JSON uyumlu rapor
    report = {
        "metadata": metadata,
        "quality_metrics": quality_summary,
        "cleaning_metrics": cleaning_summary,
        "sales_metrics": sales_summary,
    }

    total_duration = perf_counter() - total_start

    # 8. Detayli analiz sonucu
    return AnalysisResult(
        validated_df=validated_df,
        classified_df=classified_df,
        cleaned_df=cleaned_df,
        report=report,
        validation_duration=validation_duration,
        classification_duration=classification_duration,
        quality_duration=quality_duration,
        cleaning_duration=cleaning_duration,
        analytics_duration=analytics_duration,
        total_duration=total_duration,
    )


def analyze_dataframe(
    df: pd.DataFrame,
    *,
    source: str = "dataframe",
    engine: str = "pandas",
) -> dict:
    """
    DataFrame uzerinde merkezi analiz akisini calistirir.

    Orijinal DataFrame'i degistirmez.
    Terminal ciktisi veya fiziksel rapor dosyasi olusturmaz.
    JSON uyumlu analiz sonuclari dondurur.
    """

    result = analyze_dataframe_detailed(
        df,
        source=source,
        engine=engine,
    )

    return result.report


def analyze_file(
    file_path: str | Path,
    *,
    sheet_name: str | int = 0,
    nrows: int | None = None,
    encoding: str = "utf-8-sig",
    delimiter: str = ",",
    engine: str = "pandas",
) -> dict:
    """
    CSV veya Excel dosyasini yukleyerek
    merkezi analiz akisini calistirir.

    Fiziksel rapor dosyasi olusturmaz.
    JSON uyumlu analiz sonuclari dondurur.
    """

    df = load_dataset(
        file_path=file_path,
        sheet_name=sheet_name,
        nrows=nrows,
        dtype=RETAIL_DTYPES,
        encoding=encoding,
        delimiter=delimiter,
    )

    return analyze_dataframe(
        df,
        source=Path(file_path).name,
        engine=engine,
    )
