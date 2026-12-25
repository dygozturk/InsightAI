"""Reusable UI components for the InsightAI dashboard."""

import streamlit as st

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
