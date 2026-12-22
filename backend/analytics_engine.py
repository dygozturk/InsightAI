from collections.abc import Callable
from dataclasses import dataclass

import pandas as pd

from backend import analytics
from backend import sql_engine


@dataclass(frozen=True)
class AnalyticsEngine:
    """Common interface for analytics engines."""

    name: str

    sales_metrics: Callable[[pd.DataFrame], dict]

    customer_metrics: Callable[..., dict]

    product_rankings: Callable[..., dict]

    daily_metrics: Callable[[pd.DataFrame], dict]

    monthly_metrics: Callable[..., dict]

    time_series_coverage: Callable[[pd.DataFrame], dict]


def get_analytics_engine(
    engine: str = "pandas",
) -> AnalyticsEngine:
    """Select an available analytics engine."""

    if not isinstance(engine, str):
        raise TypeError(
            "Analytics engine must be a string."
        )

    if engine == "pandas":

        return AnalyticsEngine(
            name="pandas",
            sales_metrics=analytics.calculate_sales_metrics,
            customer_metrics=analytics.calculate_customer_metrics,
            product_rankings=analytics.calculate_product_rankings,
            daily_metrics=analytics.calculate_daily_metrics,
            monthly_metrics=analytics.calculate_monthly_metrics,
            time_series_coverage=analytics.calculate_time_series_coverage,
        )

    if engine == "duckdb":

        return AnalyticsEngine(
            name="duckdb",
            sales_metrics=sql_engine.calculate_sql_sales_metrics,
            customer_metrics=sql_engine.calculate_sql_customer_metrics,
            product_rankings=sql_engine.calculate_sql_product_rankings,
            daily_metrics=sql_engine.calculate_sql_daily_metrics,
            monthly_metrics=sql_engine.calculate_sql_monthly_metrics,
            time_series_coverage=sql_engine.calculate_sql_time_series_coverage,
        )

    raise ValueError(
        f"Unsupported analytics engine: {engine}"
    )
