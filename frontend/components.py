"""Reusable UI components for the InsightAI dashboard."""

from html import escape

import plotly.graph_objects as go
import streamlit as st

from frontend.charts import (
    build_monthly_revenue_chart,
    build_daily_revenue_chart,
    build_monthly_orders_chart,
    build_monthly_units_sold_chart,
    build_monthly_aov_chart,
    build_monthly_revenue_growth_chart,
    build_overview_revenue_trend_chart,
    build_overview_mini_chart,
    build_chart_detail_figure,
    build_top_revenue_customers_chart,
    build_top_revenue_products_chart,
    build_top_selling_products_chart,
    build_cleaning_distribution_chart,
    build_customer_distribution_chart,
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


# Stable metric identifiers keep the icons independent of the selected language.
KPI_ICONS = {
    "total_revenue": ":material/payments:",
    "total_orders": ":material/shopping_cart:",
    "total_units_sold": ":material/inventory_2:",
    "average_order_value": ":material/receipt_long:",
    "total_customers": ":material/groups:",
    "repeat_customer_rate": ":material/repeat:",
    "average_items_per_order": ":material/shopping_basket:",
    "average_revenue_per_customer": ":material/account_balance_wallet:",
}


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

        icon = KPI_ICONS.get(key)
        icon_options = {"icon": icon} if icon is not None else {}

        column.metric(
            label=translate(label_key, language),
            value=value,
            border=True,
            **icon_options,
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


def _show_chart_dialog(
    title: str,
    key: str,
    figure: go.Figure,
    caption: str,
    *,
    axis_titles: tuple[str, str] | None = None,
    show_all_months: bool = False,
) -> None:
    """Open an in-page, dismissible detail view of the existing chart."""

    @st.dialog(title, width="medium")
    def show() -> None:
        with st.container(key=f"chart_detail_body_{key}"):
            st.plotly_chart(
                build_chart_detail_figure(
                    figure,
                    axis_titles=axis_titles,
                    show_all_months=show_all_months,
                ),
                width="stretch",
                theme=None,
                key=f"{key}_detail",
                config={"displaylogo": False},
            )
            st.caption(caption)

    show()


def _render_chart_heading(
    title_key: str,
    figure: go.Figure | None,
    key: str,
    language: str,
    caption_key: str,
    *,
    axis_keys: tuple[str, str] | None = None,
    show_all_months: bool = False,
) -> None:
    """Place an accessible detail button next to a chart's existing title."""

    title = translate(title_key, language)
    if figure is None:
        st.subheader(title)
        return

    with st.container(
        key=f"chart_heading_{key}",
        horizontal=True,
        horizontal_alignment="distribute",
        vertical_alignment="center",
        gap="small",
    ):
        st.subheader(title)
        with st.container(key=f"chart_expand_control_{key}", width=32):
            expand_label = translate("chart.expand", language)
            opened = st.button(
                expand_label,
                icon=":material/open_in_full:",
                key=f"expand_{key}",
                help=expand_label,
                type="tertiary",
                width="stretch",
                size="small",
                wrap=False,
            )

    if opened:
        axis_titles = (
            (translate(axis_keys[0], language), translate(axis_keys[1], language))
            if axis_keys is not None
            else None
        )
        _show_chart_dialog(
            title, key, figure, translate(caption_key, language),
            axis_titles=axis_titles,
            show_all_months=show_all_months,
        )


def _render_monthly_chart(
    figure: go.Figure | None,
    data_key: str,
    language: str,
) -> None:
    """Render an observed-month chart with a consistent empty state."""

    _render_chart_heading(
        f"chart.{data_key}", figure, f"{data_key}_chart",
        language, "chart.observed_months",
    )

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

    _render_chart_heading(
        "chart.daily_revenue", figure, "daily_revenue_chart",
        language, "chart.observed_dates",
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
    _render_chart_heading(
        "chart.monthly_revenue_growth", figure, "monthly_revenue_growth_chart",
        language, "chart.comparable_growth_only",
    )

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


def render_overview_revenue_trend(
    sales_metrics: dict,
    language: str = DEFAULT_LANGUAGE,
    *,
    theme: DashboardTheme = LIGHT_THEME,
) -> None:
    """Render the main monthly area chart in the overview."""

    figure = build_overview_revenue_trend_chart(
        sales_metrics.get("monthly_revenue"), language, theme=theme,
    )
    _render_chart_heading(
        "chart.monthly_revenue_trend", figure, "monthly_revenue_chart",
        language, "chart.observed_months",
    )
    if figure is None:
        st.info(translate("chart.monthly_revenue_unavailable", language))
        return

    st.plotly_chart(
        figure,
        width="stretch",
        theme=None,
        key="monthly_revenue_chart",
        config={"displaylogo": False},
    )
    st.caption(translate("chart.observed_months", language))


def render_overview_mini_trend(
    sales_metrics: dict,
    data_key: str,
    language: str = DEFAULT_LANGUAGE,
    *,
    theme: DashboardTheme = LIGHT_THEME,
) -> None:
    """Show a dated latest value and recent observed-month mini chart."""

    builders = {
        "monthly_orders": (
            "chart.monthly_orders", build_monthly_orders_chart, 0, "field.orders",
        ),
        "monthly_units_sold": (
            "metric.total_units_sold", build_monthly_units_sold_chart, 0,
            "metric.total_units_sold",
        ),
        "monthly_aov": (
            "metric.average_order_value", build_monthly_aov_chart, 2,
            "metric.average_order_value",
        ),
        "monthly_revenue_growth": (
            "field.growth_rate", build_monthly_revenue_growth_chart, 2,
            "field.growth_rate",
        ),
    }
    title_key, builder, decimals, value_key = builders[data_key]

    figure = build_overview_mini_chart(
        sales_metrics.get(data_key), builder, language, theme=theme,
    )
    _render_chart_heading(
        title_key, figure, f"{data_key}_chart", language,
        "chart.comparable_growth_only"
        if data_key == "monthly_revenue_growth"
        else "chart.detail_recent_months",
        axis_keys=("field.month", value_key),
        show_all_months=True,
    )
    if figure is None:
        st.info(translate(f"chart.{data_key}_unavailable", language))
        return

    latest_month = figure.data[0].x[-1]
    latest_value = figure.data[0].y[-1]
    if data_key == "monthly_revenue_growth":
        value = format_percentage(latest_value, decimals, language=language)
    else:
        value = format_number(latest_value, decimals, language=language)

    st.markdown(f"**{value}** · {latest_month}")
    st.plotly_chart(
        figure,
        width="stretch",
        theme=None,
        key=f"{data_key}_chart",
        config={"displaylogo": False},
    )


def _render_ranking_chart(
    title: str,
    figure: go.Figure | None,
    key: str,
    language: str = DEFAULT_LANGUAGE,
    *,
    axis_keys: tuple[str, str] | None = None,
) -> None:
    """Render a ranking chart or its empty state."""

    _render_chart_heading(
        title, figure, key, language,
        "chart.product_ranking_preview"
        if axis_keys is not None
        else "chart.detail_ranking_note",
        axis_keys=axis_keys,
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
    compact: bool = False,
) -> None:
    """Render revenue-ranked products, with an optional Overview preview."""

    figure = build_top_revenue_products_chart(
        sales_metrics.get("top_revenue_products"),
        language=language,
        theme=theme,
        compact=compact,
    )
    _render_ranking_chart(
        "chart.top_revenue_products",
        figure,
        "top_revenue_products_chart",
        language=language,
        axis_keys=("field.revenue", "field.product") if compact else None,
    )

    if compact and figure is not None:
        st.caption(translate("chart.product_ranking_preview", language))


def render_top_selling_products(
    sales_metrics: dict,
    language: str = DEFAULT_LANGUAGE,
    *,
    theme: DashboardTheme = LIGHT_THEME,
    compact: bool = False,
) -> None:
    """Render quantity-ranked products or the overview preview."""

    figure = build_top_selling_products_chart(
        sales_metrics.get("top_selling_products"),
        language=language,
        theme=theme,
        compact=compact,
    )
    _render_ranking_chart(
        "chart.top_selling_products",
        figure,
        "top_selling_products_chart",
        language=language,
        axis_keys=("field.quantity", "field.product") if compact else None,
    )

    if compact and figure is not None:
        st.caption(translate("chart.product_ranking_preview", language))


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


def render_customer_distribution(
    sales_metrics: dict,
    language: str = DEFAULT_LANGUAGE,
    *,
    theme: DashboardTheme = LIGHT_THEME,
) -> None:
    """Render a compact donut with a matching in-page detail dialog."""
    figure = build_customer_distribution_chart(
        sales_metrics, language=language, theme=theme,
    )
    _render_chart_heading(
        "overview.customer_distribution", figure,
        "overview_customer_distribution_chart", language,
        "overview.customer_distribution_note",
    )
    if figure is None:
        st.info(translate("overview.customer_distribution_unavailable", language))
        return

    st.plotly_chart(
        figure, width="stretch", theme=None,
        key="overview_customer_distribution_chart",
        config={"displaylogo": False},
    )
    st.caption(translate("overview.customer_distribution_note", language))


def render_customer_performance(
    sales_metrics: dict,
    language: str = DEFAULT_LANGUAGE,
) -> None:
    """Show API-provided customer measures in a compact accessible table."""
    st.subheader(translate("overview.customer_performance", language))
    total = sales_metrics.get("total_customers")
    has_customers = type(total) is int and total > 0
    definitions = (
        ("overview.customer_orders_per", "average_orders_per_customer", False),
        ("overview.customer_units_per", "average_units_per_customer", False),
        ("overview.customer_revenue_per", "average_revenue_per_customer", False),
        ("overview.customer_top_share", "top_customer_revenue_share", True),
        ("overview.customer_coverage", "customer_data_coverage", True),
    )
    rows = []
    for label_key, metric_key, percentage in definitions:
        value = sales_metrics.get(metric_key)
        if not has_customers and metric_key != "customer_data_coverage":
            value = None

        formatter = format_percentage if percentage else format_number
        display = formatter(value, 2, language=language)
        label = escape(translate(label_key, language))
        rows.append(
            f'<tr><th scope="row">{label}</th><td>{escape(display)}</td></tr>'
        )

    st.html(
        '<table class="insight-customer-performance" aria-label="'
        + escape(translate("overview.customer_performance", language), quote=True)
        + '"><tbody>' + "".join(rows) + '</tbody></table>'
    )
    st.caption(translate("overview.customer_performance_note", language))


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

        figure = build_cleaning_distribution_chart(
            cleaning_metrics,
            language=language,
            theme=theme,
        )
        _render_chart_heading(
            "chart.row_retention", figure, "cleaning_distribution_chart",
            language, "chart.detail_retention_note",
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
