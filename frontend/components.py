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
)

from frontend.formatters import format_number


SALES_KPIS = (
    ("Total Revenue", "total_revenue", 2),
    ("Total Orders", "total_orders", 0),
    ("Units Sold", "total_units_sold", 0),
    ("Average Order Value", "average_order_value", 2),
)


def render_sales_kpis(sales_metrics: dict) -> None:
    """Render the primary sales KPI cards."""

    columns = st.columns(len(SALES_KPIS))

    for column, definition in zip(
        columns,
        SALES_KPIS,
        strict=True,
    ):
        label, key, decimal_places = definition

        column.metric(
            label=label,
            value=format_number(
                sales_metrics.get(key),
                decimal_places,
            ),
            border=True,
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
