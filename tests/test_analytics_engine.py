import pytest

from backend import analytics
from backend import sql_engine

from backend.analytics_engine import (
    AnalyticsEngine,
    get_analytics_engine,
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
