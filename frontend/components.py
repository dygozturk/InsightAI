"""Reusable UI components for the InsightAI dashboard."""

import plotly.graph_objects as go
import streamlit as st

from frontend.charts import (
    build_monthly_revenue_chart,
    build_daily_revenue_chart,
    build_monthly_orders_chart,
    build_monthly_units_sold_chart,
    build_monthly_aov_chart,
    build_monthly_revenue_growth_chart,
    build_top_revenue_customers_chart,
    build_top_revenue_products_chart,
    build_top_selling_products_chart,
    build_cleaning_distribution_chart,
)

from frontend.formatters import (
    MISSING_VALUE,
    format_number,
    format_percentage,
)

from frontend.i18n import (
    DEFAULT_LANGUAGE,
    translate,
)

from frontend.theme import (
    DashboardTheme,
    LIGHT_THEME,
)


SALES_KPIS = (
    ("metric.total_revenue", "total_revenue", 2, ""),
    ("metric.total_orders", "total_orders", 0, ""),
    ("metric.total_units_sold", "total_units_sold", 0, ""),
    ("metric.average_order_value", "average_order_value", 2, ""),
)

OVERVIEW_SECONDARY_KPIS = (
    ("metric.total_customers", "total_customers", 0, ""),
    ("metric.repeat_customer_rate", "repeat_customer_rate", 2, "%"),
    ("metric.average_items_per_order", "average_items_per_order", 2, ""),
    (
        "metric.average_revenue_per_customer",
        "average_revenue_per_customer",
        2,
        "",
    ),
)


QUALITY_KPIS = (
    ("metric.total_rows", "total_rows", 0, ""),
    ("metric.total_columns", "total_columns", 0, ""),
    ("metric.missing_values", "missing_values", 0, ""),
    ("metric.duplicate_rows", "duplicate_rows", 0, ""),
    ("metric.invalid_quantity", "invalid_quantity", 0, ""),
    ("metric.invalid_price", "invalid_price", 0, ""),
)

CLEANING_KPIS = (
    ("metric.raw_rows", "raw_rows", 0, ""),
    ("metric.cleaned_rows", "cleaned_rows", 0, ""),
    ("metric.removed_rows", "removed_rows", 0, ""),
    ("metric.retention_rate", "retention_rate", 2, "%"),
)

REMAINING_QUALITY_KPIS = (
    (
        "metric.remaining_duplicates",
        "remaining_duplicates",
        0,
        "",
    ),
    (
        "metric.remaining_missing_customers",
        "remaining_missing_customers",
        0,
        "",
    ),
)


def _render_kpi_cards(
    metrics: dict,
    definitions: tuple,
    language: str = DEFAULT_LANGUAGE,
) -> None:
    """Render localized reusable metric cards."""

    columns = st.columns(len(definitions))

    for column, definition in zip(
        columns,
        definitions,
        strict=True,
    ):
        label_key, key, decimal_places, suffix = definition

        if suffix == "%":
            value = format_percentage(
                metrics.get(key),
                decimal_places,
                language=language,
            )

        else:
            value = format_number(
                metrics.get(key),
                decimal_places,
                language=language,
            )

            if value != MISSING_VALUE:
                value += suffix

        column.metric(
            label=translate(label_key, language),
            value=value,
            border=True,
        )

def render_sales_kpis(
    sales_metrics: dict,
    language: str = DEFAULT_LANGUAGE,
) -> None:
    """Render the primary sales KPI cards."""

    _render_kpi_cards(
        sales_metrics,
        SALES_KPIS,
        language=language,
    )


def render_overview_secondary_kpis(
    sales_metrics: dict,
    language: str = DEFAULT_LANGUAGE,
) -> None:
    """Render the additional customer and basket KPIs on Overview."""

    _render_kpi_cards(
        sales_metrics,
        OVERVIEW_SECONDARY_KPIS,
        language=language,
    )


def _render_monthly_chart(
    figure: go.Figure | None,
    data_key: str,
    language: str,
) -> None:
    """Render an observed-month chart with a consistent empty state."""

    st.subheader(translate(f"chart.{data_key}", language))

    if figure is None:
        st.info(translate(f"chart.{data_key}_unavailable", language))
        return

    st.plotly_chart(
        figure,
        width="stretch",
        theme=None,
        key=f"{data_key}_chart",
        config={"displaylogo": False},
    )
    st.caption(translate("chart.observed_months", language))


def render_monthly_revenue(
    sales_metrics: dict,
    language: str = DEFAULT_LANGUAGE,
    *,
    theme: DashboardTheme = LIGHT_THEME,
) -> None:
    """Render the monthly revenue chart."""

    _render_monthly_chart(
        build_monthly_revenue_chart(
            sales_metrics.get("monthly_revenue"),
            language=language,
            theme=theme,
        ),
        "monthly_revenue",
        language,
    )


def render_daily_revenue(
    sales_metrics: dict,
    language: str = DEFAULT_LANGUAGE,
    *,
    theme: DashboardTheme = LIGHT_THEME,
) -> None:
    """Render the daily revenue chart."""

    figure = build_daily_revenue_chart(
        sales_metrics.get("daily_revenue"),
        language=language,
        theme=theme,
    )

    st.subheader(
        translate("chart.daily_revenue", language)
    )

    if figure is None:
        st.info(
            translate(
                "chart.daily_revenue_unavailable",
                language,
            )
        )
        return

    st.plotly_chart(
        figure,
        width="stretch",
        theme=None,
        key="daily_revenue_chart",
        config={"displaylogo": False},
    )

    st.caption(
        translate("chart.observed_dates", language)
    )


def render_monthly_orders(
    sales_metrics: dict,
    language: str = DEFAULT_LANGUAGE,
    *,
    theme: DashboardTheme = LIGHT_THEME,
) -> None:
    """Render the monthly orders chart."""

    _render_monthly_chart(
        build_monthly_orders_chart(
            sales_metrics.get("monthly_orders"),
            language=language,
            theme=theme,
        ),
        "monthly_orders",
        language,
    )


def render_monthly_units_sold(
    sales_metrics: dict,
    language: str = DEFAULT_LANGUAGE,
    *,
    theme: DashboardTheme = LIGHT_THEME,
) -> None:
    """Render the monthly sold-unit chart."""

    _render_monthly_chart(
        build_monthly_units_sold_chart(
            sales_metrics.get("monthly_units_sold"),
            language=language,
            theme=theme,
        ),
        "monthly_units_sold",
        language,
    )


def render_monthly_aov(
    sales_metrics: dict,
    language: str = DEFAULT_LANGUAGE,
    *,
    theme: DashboardTheme = LIGHT_THEME,
) -> None:
    """Render the monthly average-order-value chart."""

    _render_monthly_chart(
        build_monthly_aov_chart(
            sales_metrics.get("monthly_aov"),
            language=language,
            theme=theme,
        ),
        "monthly_aov",
        language,
    )


def render_monthly_revenue_growth(
    sales_metrics: dict,
    language: str = DEFAULT_LANGUAGE,
    *,
    theme: DashboardTheme = LIGHT_THEME,
) -> None:
    """Show comparable growth and explain why other months are omitted."""

    figure = build_monthly_revenue_growth_chart(
        sales_metrics.get("monthly_revenue_growth"),
        language=language,
        theme=theme,
    )
    st.subheader(translate("chart.monthly_revenue_growth", language))

    if figure is None:
        st.info(translate("chart.monthly_revenue_growth_unavailable", language))
    else:
        st.plotly_chart(
            figure,
            width="stretch",
            theme=None,
            key="monthly_revenue_growth_chart",
            config={"displaylogo": False},
        )

    st.caption(translate("chart.comparable_growth_only", language))


def _render_ranking_chart(
    title: str,
    figure: go.Figure | None,
    key: str,
    language: str = DEFAULT_LANGUAGE,
) -> None:
    """Render a ranking chart or its empty state."""

    st.subheader(
        translate(title, language)
    )

    if figure is None:
        st.info(
            translate("chart.ranking_unavailable", language)
        )
        return

    st.plotly_chart(
        figure,
        width="stretch",
        theme=None,
        key=key,
        config={"displaylogo": False},
    )


def render_top_revenue_products(
    sales_metrics: dict,
    language: str = DEFAULT_LANGUAGE,
    *,
    theme: DashboardTheme = LIGHT_THEME,
) -> None:
    """Render revenue-ranked products."""

    _render_ranking_chart(
        "chart.top_revenue_products",
        build_top_revenue_products_chart(
            sales_metrics.get("top_revenue_products"),
            language=language,
            theme=theme,
        ),
        "top_revenue_products_chart",
        language=language,
    )


def render_top_selling_products(
    sales_metrics: dict,
    language: str = DEFAULT_LANGUAGE,
    *,
    theme: DashboardTheme = LIGHT_THEME,
) -> None:
    """Render quantity-ranked products."""

    _render_ranking_chart(
        "chart.top_selling_products",
        build_top_selling_products_chart(
            sales_metrics.get("top_selling_products"),
            language=language,
            theme=theme,
        ),
        "top_selling_products_chart",
        language=language,
    )


def render_top_revenue_customers(
    sales_metrics: dict,
    language: str = DEFAULT_LANGUAGE,
    *,
    theme: DashboardTheme = LIGHT_THEME,
) -> None:
    """Render revenue-ranked customers."""

    _render_ranking_chart(
        "chart.top_revenue_customers",
        build_top_revenue_customers_chart(
            sales_metrics.get("top_revenue_customers"),
            language=language,
            theme=theme,
        ),
        "top_revenue_customers_chart",
        language=language,
    )


def render_rankings(
    sales_metrics: dict,
    language: str = DEFAULT_LANGUAGE,
    *,
    theme: DashboardTheme = LIGHT_THEME,
) -> None:
    """Render all product and customer ranking charts."""

    render_top_revenue_products(
        sales_metrics, language=language, theme=theme,
    )
    render_top_selling_products(
        sales_metrics, language=language, theme=theme,
    )
    render_top_revenue_customers(
        sales_metrics, language=language, theme=theme,
    )


def render_data_quality(
    report: dict,
    language: str = DEFAULT_LANGUAGE,
    *,
    theme: DashboardTheme = LIGHT_THEME,
) -> None:
    """Render data quality and cleaning results."""

    quality_metrics = report.get("quality_metrics")
    cleaning_metrics = report.get("cleaning_metrics")

    st.subheader(
        translate("quality.pre_cleaning", language)
    )

    if isinstance(quality_metrics, dict):
        _render_kpi_cards(
            quality_metrics,
            QUALITY_KPIS[:3],
            language=language,
        )

        _render_kpi_cards(
            quality_metrics,
            QUALITY_KPIS[3:],
            language=language,
        )

    else:
        st.info(
            translate("quality.unavailable", language)
        )

    st.divider()

    st.subheader(
        translate("quality.cleaning_summary", language)
    )

    if isinstance(cleaning_metrics, dict):
        _render_kpi_cards(
            cleaning_metrics,
            CLEANING_KPIS,
            language=language,
        )

        st.subheader(
            translate("chart.row_retention", language)
        )

        figure = build_cleaning_distribution_chart(
            cleaning_metrics,
            language=language,
            theme=theme,
        )

        if figure is None:
            st.info(
                translate(
                    "chart.row_retention_unavailable",
                    language,
                )
            )

        else:
            st.plotly_chart(
                figure,
                width="stretch",
                theme=None,
                key="cleaning_distribution_chart",
                config={"displaylogo": False},
            )

        st.subheader(
            translate("quality.remaining_checks", language)
        )

        _render_kpi_cards(
            cleaning_metrics,
            REMAINING_QUALITY_KPIS,
            language=language,
        )

    else:
        st.info(
            translate("quality.cleaning_unavailable", language)
        )
