"""Reusable UI components for the InsightAI dashboard."""

import plotly.graph_objects as go
import streamlit as st

from frontend.charts import (
    build_monthly_revenue_chart,
    build_daily_revenue_chart,
    build_monthly_orders_chart,
    build_top_revenue_customers_chart,
    build_top_revenue_products_chart,
    build_top_selling_products_chart,
    build_cleaning_distribution_chart,
)

from frontend.formatters import format_number


SALES_KPIS = (
    ("Total Revenue", "total_revenue", 2, ""),
    ("Total Orders", "total_orders", 0, ""),
    ("Units Sold", "total_units_sold", 0, ""),
    ("Average Order Value", "average_order_value", 2, ""),
)

QUALITY_KPIS = (
    ("Total Rows", "total_rows", 0, ""),
    ("Analyzed Columns", "total_columns", 0, ""),
    ("Missing Values", "missing_values", 0, ""),
    ("Duplicate Rows", "duplicate_rows", 0, ""),
    ("Invalid Quantity", "invalid_quantity", 0, ""),
    ("Invalid Price", "invalid_price", 0, ""),
)

CLEANING_KPIS = (
    ("Raw Rows", "raw_rows", 0, ""),
    ("Cleaned Rows", "cleaned_rows", 0, ""),
    ("Removed Rows", "removed_rows", 0, ""),
    ("Retention Rate", "retention_rate", 2, "%"),
)

REMAINING_QUALITY_KPIS = (
    ("Remaining Duplicates", "remaining_duplicates", 0, ""),
    ("Missing Customers", "remaining_missing_customers", 0, ""),
)


def _render_kpi_cards(
    metrics: dict,
    definitions: tuple,
) -> None:
    """Render reusable metric cards."""

    columns = st.columns(len(definitions))

    for column, definition in zip(
        columns,
        definitions,
        strict=True,
    ):
        label, key, decimal_places, suffix = definition

        value = format_number(
            metrics.get(key),
            decimal_places,
        )

        if value != "—":
            value += suffix

        column.metric(
            label=label,
            value=value,
            border=True,
        )


def render_sales_kpis(sales_metrics: dict) -> None:
    """Render the primary sales KPI cards."""

    _render_kpi_cards(
        sales_metrics,
        SALES_KPIS,
    )


def render_monthly_revenue(
    sales_metrics: dict,
) -> None:
    """Render the monthly revenue chart."""

    figure = build_monthly_revenue_chart(
        sales_metrics.get("monthly_revenue"),
    )

    st.subheader("Monthly Revenue")

    if figure is None:
        st.info("Monthly revenue data is unavailable.")
        return

    st.plotly_chart(
        figure,
        width="stretch",
        key="monthly_revenue_chart",
        config={"displaylogo": False},
    )

    st.caption(
        "Only months present in the dataset are shown."
    )

def render_daily_revenue(
    sales_metrics: dict,
) -> None:
    """Render the daily revenue chart."""

    figure = build_daily_revenue_chart(
        sales_metrics.get("daily_revenue"),
    )

    st.subheader("Daily Revenue")

    if figure is None:
        st.info("Daily revenue data is unavailable.")
        return

    st.plotly_chart(
        figure,
        width="stretch",
        key="daily_revenue_chart",
        config={"displaylogo": False},
    )

    st.caption(
        "The line connects observed dates. "
        "Missing dates are not filled with zero."
    )

def render_monthly_orders(
    sales_metrics: dict,
) -> None:
    """Render the monthly orders chart."""

    figure = build_monthly_orders_chart(
        sales_metrics.get("monthly_orders"),
    )

    st.subheader("Monthly Orders")

    if figure is None:
        st.info("Monthly orders data is unavailable.")
        return

    st.plotly_chart(
        figure,
        width="stretch",
        key="monthly_orders_chart",
        config={"displaylogo": False},
    )

    st.caption(
        "Only months present in the dataset are shown."
    )

def _render_ranking_chart(
    title: str,
    figure: go.Figure | None,
    key: str,
) -> None:
    """Render a ranking chart or its empty state."""

    st.subheader(title)

    if figure is None:
        st.info("Ranking data is unavailable.")
        return

    st.plotly_chart(
        figure,
        width="stretch",
        key=key,
        config={"displaylogo": False},
    )


def render_rankings(
    sales_metrics: dict,
) -> None:
    """Render product and customer ranking charts."""

    _render_ranking_chart(
        "Top Revenue Products",
        build_top_revenue_products_chart(
            sales_metrics.get("top_revenue_products"),
        ),
        "top_revenue_products_chart",
    )

    _render_ranking_chart(
        "Top Selling Products",
        build_top_selling_products_chart(
            sales_metrics.get("top_selling_products"),
        ),
        "top_selling_products_chart",
    )

    _render_ranking_chart(
        "Top Revenue Customers",
        build_top_revenue_customers_chart(
            sales_metrics.get("top_revenue_customers"),
        ),
        "top_revenue_customers_chart",
    )

def render_data_quality(report: dict) -> None:
    """Render data quality and cleaning results."""

    quality_metrics = report.get("quality_metrics")
    cleaning_metrics = report.get("cleaning_metrics")

    st.subheader("Pre-cleaning Data Quality")

    if isinstance(quality_metrics, dict):
        _render_kpi_cards(
            quality_metrics,
            QUALITY_KPIS[:3],
        )

        _render_kpi_cards(
            quality_metrics,
            QUALITY_KPIS[3:],
        )

    else:
        st.info("Data quality metrics are unavailable.")

    st.divider()

    st.subheader("Cleaning Summary")

    if isinstance(cleaning_metrics, dict):
        _render_kpi_cards(
            cleaning_metrics,
            CLEANING_KPIS,
        )

        st.subheader("Row Retention")

        figure = build_cleaning_distribution_chart(
            cleaning_metrics,
        )

        if figure is None:
            st.info("Row retention data is unavailable.")

        else:
            st.plotly_chart(
                figure,
                width="stretch",
                key="cleaning_distribution_chart",
                config={"displaylogo": False},
            )

        st.subheader("Remaining Quality Checks")

        _render_kpi_cards(
            cleaning_metrics,
            REMAINING_QUALITY_KPIS,
        )

    else:
        st.info("Cleaning metrics are unavailable.")
