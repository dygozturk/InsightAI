import pandas as pd
import pytest

from backend import analytics
from backend import sql_engine

from backend.analytics import generate_sales_summary

from backend.analytics_engine import (
    AnalyticsEngine,
    get_analytics_engine,
)

from backend.analysis_service import (
    analyze_dataframe,
    analyze_dataframe_detailed,
    analyze_file,
)


def test_get_default_analytics_engine():

    engine = get_analytics_engine()

    assert isinstance(engine, AnalyticsEngine)

    assert engine.name == "pandas"


def test_get_pandas_analytics_engine():

    engine = get_analytics_engine("pandas")

    assert engine.name == "pandas"

    assert engine.sales_metrics is (
        analytics.calculate_sales_metrics
    )

    assert engine.customer_metrics is (
        analytics.calculate_customer_metrics
    )

    assert engine.product_rankings is (
        analytics.calculate_product_rankings
    )

    assert engine.daily_metrics is (
        analytics.calculate_daily_metrics
    )

    assert engine.monthly_metrics is (
        analytics.calculate_monthly_metrics
    )

    assert engine.time_series_coverage is (
        analytics.calculate_time_series_coverage
    )


def test_get_duckdb_analytics_engine():

    engine = get_analytics_engine("duckdb")

    assert engine.name == "duckdb"

    assert engine.sales_metrics is (
        sql_engine.calculate_sql_sales_metrics
    )

    assert engine.customer_metrics is (
        sql_engine.calculate_sql_customer_metrics
    )

    assert engine.product_rankings is (
        sql_engine.calculate_sql_product_rankings
    )

    assert engine.daily_metrics is (
        sql_engine.calculate_sql_daily_metrics
    )

    assert engine.monthly_metrics is (
        sql_engine.calculate_sql_monthly_metrics
    )

    assert engine.time_series_coverage is (
        sql_engine.calculate_sql_time_series_coverage
    )


@pytest.mark.parametrize(
    "engine_name",
    ["", "sqlite", "unknown"],
)
def test_unsupported_analytics_engine(engine_name):

    with pytest.raises(
        ValueError,
        match="Unsupported analytics engine",
    ):

        get_analytics_engine(engine_name)


@pytest.mark.parametrize(
    "engine_name",
    [None, 123, True],
)
def test_invalid_analytics_engine_type(engine_name):

    with pytest.raises(
        TypeError,
        match="Analytics engine must be a string",
    ):

        get_analytics_engine(engine_name)

@pytest.fixture
def engine_summary_df():
    return pd.DataFrame({
        "Invoice": [
            "001", "001", "002",
            "003", "004", "005"
        ],
        "StockCode": [
            "85048", "22041", "85048",
            "22041", "12345", "POST"
        ],
        "Description": [
            "Kalem", "Defter", "Kalem",
            "Defter", "Silgi", "Postage"
        ],
        "Quantity": [2, 1, 4, 3, 1, 2],
        "Price": [3.5, 5.0, 3.5, 2.0, 8.0, 4.0],
        "InvoiceDate": pd.to_datetime([
            "2009-12-01",
            "2009-12-01",
            "2009-12-02",
            "2010-01-01",
            "2010-03-01",
            "2010-03-02",
        ]),
        "Customer ID": [
            "101", "101", "102",
            "101", None, "103"
        ],
        "Country": [
            "Turkey", "Turkey", "France",
            "Turkey", "France", "Turkey"
        ],
    })

def test_sales_summary_default_engine(engine_summary_df):

    default_result = generate_sales_summary(
        engine_summary_df
    )

    explicit_result = generate_sales_summary(
        engine_summary_df,
        engine="pandas",
    )

    assert default_result == explicit_result

def test_sales_summary_engine_parity(engine_summary_df):

    pandas_result = generate_sales_summary(
        engine_summary_df,
        engine="pandas",
    )

    duckdb_result = generate_sales_summary(
        engine_summary_df,
        engine="duckdb",
    )

    assert duckdb_result == pandas_result

@pytest.mark.parametrize(
    "engine",
    ["pandas", "duckdb"],
)
def test_sales_summary_engine_preserves_dataframe(
    engine_summary_df,
    engine,
):
    original = engine_summary_df.copy(deep=True)

    generate_sales_summary(
        engine_summary_df,
        engine=engine,
    )

    pd.testing.assert_frame_equal(
        engine_summary_df,
        original,
    )

def test_sales_summary_unsupported_engine(
    engine_summary_df,
):
    with pytest.raises(
        ValueError,
        match="Unsupported analytics engine",
    ):
        generate_sales_summary(
            engine_summary_df,
            engine="invalid",
        )

def test_sales_summary_invalid_engine_type(
    engine_summary_df,
):
    with pytest.raises(
        TypeError,
        match="Analytics engine must be a string",
    ):
        generate_sales_summary(
            engine_summary_df,
            engine=123,
        )

@pytest.mark.parametrize(
    "entrypoint",
    ["detailed", "dataframe", "file"],
)
def test_analysis_service_engine_parity(
    engine_summary_df,
    tmp_path,
    monkeypatch,
    entrypoint,
):
    sql_calls = []

    original_sql_function = (
        sql_engine.calculate_sql_sales_metrics
    )

    def tracked_sql_function(dataframe):

        sql_calls.append(len(dataframe))

        return original_sql_function(dataframe)

    monkeypatch.setattr(
        sql_engine,
        "calculate_sql_sales_metrics",
        tracked_sql_function,
    )

    file_path = tmp_path / "sales.csv"

    engine_summary_df.to_csv(
        file_path,
        index=False,
    )

    def run_analysis(engine):

        if entrypoint == "detailed":
            return analyze_dataframe_detailed(
                engine_summary_df,
                engine=engine,
            ).report

        if entrypoint == "dataframe":
            return analyze_dataframe(
                engine_summary_df,
                engine=engine,
            )

        return analyze_file(
            file_path,
            engine=engine,
        )

    pandas_report = run_analysis("pandas")

    assert sql_calls == []

    duckdb_report = run_analysis("duckdb")

    assert len(sql_calls) == 1

    for key in (
        "quality_metrics",
        "cleaning_metrics",
        "sales_metrics",
    ):
        assert duckdb_report[key] == pandas_report[key]

def test_analysis_service_default_engine(
    engine_summary_df,
):
    default_report = analyze_dataframe(
        engine_summary_df
    )

    explicit_report = analyze_dataframe(
        engine_summary_df,
        engine="pandas",
    )

    for key in (
        "quality_metrics",
        "cleaning_metrics",
        "sales_metrics",
    ):
        assert default_report[key] == explicit_report[key]

def test_analysis_service_unsupported_engine(
    engine_summary_df,
):
    with pytest.raises(
        ValueError,
        match="Unsupported analytics engine",
    ):
        analyze_dataframe(
            engine_summary_df,
            engine="invalid",
        )
