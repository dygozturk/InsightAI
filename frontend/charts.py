"""Interactive Plotly charts for InsightAI."""

import math

import plotly.graph_objects as go

from frontend.i18n import (
    DEFAULT_LANGUAGE,
    translate,
)

from frontend.formatters import (
    format_percentage,
    get_date_format,
    get_number_separators,
)

from frontend.theme import (
    DashboardTheme,
    LIGHT_THEME,
)


def _apply_chart_theme(
    figure: go.Figure,
    theme: DashboardTheme,
) -> None:
    """Apply shared dashboard colors to a Plotly figure."""

    figure.update_layout(
        template="none",
        paper_bgcolor=theme.surface,
        plot_bgcolor=theme.surface,
        font=dict(
            color=theme.text,
            family="Manrope, Segoe UI, sans-serif",
        ),
        colorway=list(theme.chart_colors),
        hoverlabel=dict(
            bgcolor=theme.surface,
            bordercolor=theme.border,
            font=dict(color=theme.text),
        ),
        legend=dict(font=dict(color=theme.text)),
    )

    axis_style = dict(
        gridcolor=theme.border,
        linecolor=theme.border,
        zerolinecolor=theme.border,
        tickfont=dict(color=theme.muted_text),
        automargin=True,
        title=dict(font=dict(color=theme.text), standoff=12),
    )

    figure.update_xaxes(**axis_style)
    figure.update_yaxes(**axis_style)


def _integer_tick_step(values: list[int]) -> int:
    """Keep count axes integer-valued without dense ticks."""

    return max(1, (max(values) + 4) // 5)


def _build_monthly_bar_chart(
    records: object,
    value_key: str,
    label: str,
    value_format: str,
    language: str = DEFAULT_LANGUAGE,
    *,
    color: str,
    theme: DashboardTheme = LIGHT_THEME,
) -> go.Figure | None:
    """Build a reusable monthly bar chart."""

    if not isinstance(records, list) or not records:
        return None

    sorted_records = sorted(
        records,
        key=lambda row: row["Month"],
    )

    months = [
        row["Month"]
        for row in sorted_records
    ]

    values = [
        row[value_key]
        for row in sorted_records
    ]

    figure = go.Figure(
        data=[
            go.Bar(
                x=months,
                y=values,
                marker_color=color,
                hovertemplate=(
                    f"%{{x}}<br>{label}: "
                    f"%{{y:{value_format}}}"
                    "<extra></extra>"
                ),
            )
        ]
    )

    figure.update_layout(
        separators="".join(get_number_separators(language)),
        height=230,
        xaxis_title=translate("field.month", language),
        yaxis_title=label,
        showlegend=False,
        margin=dict(
            l=65,
            r=16,
            t=12,
            b=48,
        ),
    )

    figure.update_xaxes(
        type="category",
        categoryorder="array",
        categoryarray=months,
    )

    figure.update_yaxes(rangemode="tozero")

    if value_format == ",d":
        figure.update_yaxes(
            tickmode="linear",
            tick0=0,
            dtick=_integer_tick_step(values),
            tickformat=",d",
        )

    _apply_chart_theme(figure, theme)
    return figure


def build_monthly_revenue_chart(
    records: object,
    language: str = DEFAULT_LANGUAGE,
    *,
    theme: DashboardTheme = LIGHT_THEME,
) -> go.Figure | None:
    """Build the monthly revenue chart."""

    return _build_monthly_bar_chart(
        records,
        "Revenue",
        translate("field.revenue", language),
        ",.2f",
        language=language,
        color=theme.chart_colors[0],
        theme=theme,
    )


def build_monthly_orders_chart(
    records: object,
    language: str = DEFAULT_LANGUAGE,
    *,
    theme: DashboardTheme = LIGHT_THEME,
) -> go.Figure | None:
    """Build the monthly orders chart."""

    return _build_monthly_bar_chart(
        records,
        "Orders",
        translate("field.orders", language),
        ",d",
        language=language,
        color=theme.chart_colors[1],
        theme=theme,
    )


def build_monthly_units_sold_chart(
    records: object,
    language: str = DEFAULT_LANGUAGE,
    *,
    theme: DashboardTheme = LIGHT_THEME,
) -> go.Figure | None:
    """Build monthly sold-unit counts."""

    return _build_monthly_bar_chart(
        records,
        "Units",
        translate("metric.total_units_sold", language),
        ",d",
        language=language,
        color=theme.chart_colors[2],
        theme=theme,
    )


def build_monthly_aov_chart(
    records: object,
    language: str = DEFAULT_LANGUAGE,
    *,
    theme: DashboardTheme = LIGHT_THEME,
) -> go.Figure | None:
    """Build monthly average order values."""

    return _build_monthly_bar_chart(
        records,
        "AOV",
        translate("metric.average_order_value", language),
        ",.2f",
        language=language,
        color=theme.chart_colors[3],
        theme=theme,
    )


def _comparable_growth_value(row: dict) -> int | float | None:
    """Return a finite percentage only when the backend marks it comparable."""

    value = row.get("GrowthRate")
    if (
        row.get("IsComparable") is not True
        or row.get("GrowthStatus") != "comparable"
        or type(value) not in (int, float)
        or not math.isfinite(value)
    ):
        return None
    return value


def build_monthly_revenue_growth_chart(
    records: object,
    language: str = DEFAULT_LANGUAGE,
    *,
    theme: DashboardTheme = LIGHT_THEME,
) -> go.Figure | None:
    """Plot comparable month-over-month percentages without inventing zeros."""

    if not isinstance(records, list) or not records:
        return None

    if any(
        not isinstance(row, dict)
        or not isinstance(row.get("Month"), str)
        or not row["Month"]
        for row in records
    ):
        return None

    ordered = sorted(records, key=lambda row: row["Month"])
    months = [row["Month"] for row in ordered]
    rates = [_comparable_growth_value(row) for row in ordered]

    if all(rate is None for rate in rates):
        return None

    label = translate("field.growth_rate", language)
    hovertemplate = (
        f"%{{x}}<br>{label}: %{{y:,.2f}}%"
        "<extra></extra>"
    )
    colors = [
        theme.chart_colors[0]
        if rate is None or rate >= 0
        else theme.chart_colors[1]
        for rate in rates
    ]

    figure = go.Figure(
        go.Bar(
            x=months,
            y=rates,
            marker_color=colors,
            hovertemplate=hovertemplate,
        )
    )

    # A comparable zero remains visible, unlike an excluded month (None).
    zero_months = [
        month
        for month, rate in zip(months, rates, strict=True)
        if rate == 0
    ]
    if zero_months:
        figure.add_trace(
            go.Scatter(
                x=zero_months,
                y=[0] * len(zero_months),
                mode="markers",
                marker=dict(color=theme.chart_colors[0], size=7),
                hovertemplate=hovertemplate,
                showlegend=False,
            )
        )

    figure.update_layout(
        separators="".join(get_number_separators(language)),
        height=230,
        xaxis_title=translate("field.month", language),
        yaxis_title=label,
        showlegend=False,
        margin=dict(l=65, r=16, t=12, b=48),
    )
    figure.update_xaxes(
        type="category",
        categoryorder="array",
        categoryarray=months,
    )
    figure.update_yaxes(
        rangemode="tozero",
        tickformat=",.1f",
        ticksuffix="%",
    )
    _apply_chart_theme(figure, theme)
    figure.update_yaxes(
        zeroline=True,
        zerolinecolor=theme.muted_text,
        zerolinewidth=1,
    )
    return figure


def build_daily_revenue_chart(
    records: object,
    language: str = DEFAULT_LANGUAGE,
    *,
    theme: DashboardTheme = LIGHT_THEME,
) -> go.Figure | None:
    """Build a daily revenue line chart."""

    if not isinstance(records, list) or not records:
        return None

    sorted_records = sorted(
        records,
        key=lambda row: row["Date"],
    )

    dates = [
        row["Date"]
        for row in sorted_records
    ]

    revenues = [
        row["Revenue"]
        for row in sorted_records
    ]

    revenue_label = translate(
        "field.revenue",
        language,
    )

    date_format = get_date_format(language)

    figure = go.Figure(
        data=[
            go.Scatter(
                x=dates,
                y=revenues,
                mode="lines+markers",
                line=dict(
                    color=theme.chart_colors[0],
                    width=2.5,
                ),
                marker=dict(size=6),
                hovertemplate=(
                    f"%{{x|{date_format}}}<br>"
                    f"{revenue_label}: %{{y:,.2f}}"
                    "<extra></extra>"
                ),
            )
        ]
    )

    figure.update_layout(
        separators="".join(get_number_separators(language)),
        height=340,
        xaxis_title=translate("field.date", language),
        yaxis_title=revenue_label,
        showlegend=False,
        margin=dict(
            l=65,
            r=16,
            t=12,
            b=48,
        ),
    )

    figure.update_xaxes(
        type="date",
        tickformat=date_format,
    )

    figure.update_yaxes(rangemode="tozero")

    _apply_chart_theme(figure, theme)
    return figure


def _build_ranking_chart(
    records: object,
    label_key: str,
    value_key: str,
    category_label: str,
    value_label: str,
    value_format: str,
    description_key: str | None = None,
    language: str = DEFAULT_LANGUAGE,
    *,
    color: str,
    theme: DashboardTheme = LIGHT_THEME,
) -> go.Figure | None:
    """Build a reusable horizontal ranking chart."""

    if not isinstance(records, list) or not records:
        return None

    labels = [
        str(row[label_key])
        for row in records
    ]

    values = [
        row[value_key]
        for row in records
    ]

    hovertemplate = (
        f"{category_label}: %{{y}}<br>"
        f"{value_label}: %{{x:{value_format}}}"
    )

    descriptions = None

    if description_key is not None:
        unavailable = translate(
            "common.not_available",
            language,
        )

        descriptions = [
            row.get(description_key) or unavailable
            for row in records
        ]

        product_label = translate(
            "field.product",
            language,
        )

        hovertemplate += (
            f"<br>{product_label}: %{{customdata}}"
        )

    hovertemplate += "<extra></extra>"

    figure = go.Figure(
        data=[
            go.Bar(
                x=values,
                y=labels,
                orientation="h",
                marker_color=color,
                customdata=descriptions,
                hovertemplate=hovertemplate,
            )
        ]
    )

    figure.update_layout(
        separators="".join(get_number_separators(language)),
        height=max(300, 80 + len(labels) * 34),
        xaxis_title=value_label,
        yaxis_title=category_label,
        showlegend=False,
        margin=dict(
            l=20,
            r=20,
            t=20,
            b=35,
        ),
    )

    figure.update_yaxes(
        type="category",
        categoryorder="array",
        categoryarray=labels,
        autorange="reversed",
        automargin=True,
    )

    figure.update_xaxes(rangemode="tozero")

    if value_format == ",d":
        figure.update_xaxes(
            tickmode="linear",
            tick0=0,
            dtick=_integer_tick_step(values),
            tickformat=",d",
        )

    _apply_chart_theme(figure, theme)
    return figure


def build_top_revenue_products_chart(
    records: object,
    language: str = DEFAULT_LANGUAGE,
    *,
    theme: DashboardTheme = LIGHT_THEME,
) -> go.Figure | None:
    """Build the top revenue products chart."""

    return _build_ranking_chart(
        records,
        "StockCode",
        "Revenue",
        translate("field.stock_code", language),
        translate("field.revenue", language),
        ",.2f",
        description_key="Description",
        language=language,
        color=theme.chart_colors[0],
        theme=theme,
    )


def build_top_selling_products_chart(
    records: object,
    language: str = DEFAULT_LANGUAGE,
    *,
    theme: DashboardTheme = LIGHT_THEME,
) -> go.Figure | None:
    """Build the top selling products chart."""

    return _build_ranking_chart(
        records,
        "StockCode",
        "Quantity",
        translate("field.stock_code", language),
        translate("field.quantity", language),
        ",d",
        description_key="Description",
        language=language,
        color=theme.chart_colors[2],
        theme=theme,
    )


def build_top_revenue_customers_chart(
    records: object,
    language: str = DEFAULT_LANGUAGE,
    *,
    theme: DashboardTheme = LIGHT_THEME,
) -> go.Figure | None:
    """Build the top revenue customers chart."""

    return _build_ranking_chart(
        records,
        "Customer ID",
        "Revenue",
        translate("field.customer_id", language),
        translate("field.revenue", language),
        ",.2f",
        language=language,
        color=theme.chart_colors[0],
        theme=theme,
    )


def build_cleaning_distribution_chart(
    cleaning_metrics: object,
    language: str = DEFAULT_LANGUAGE,
    *,
    theme: DashboardTheme = LIGHT_THEME,
) -> go.Figure | None:
    """Build a chart for retained and removed rows."""

    if not isinstance(cleaning_metrics, dict):
        return None

    raw_rows = cleaning_metrics.get("raw_rows")
    cleaned_rows = cleaning_metrics.get("cleaned_rows")
    removed_rows = cleaning_metrics.get("removed_rows")

    for value in (
        raw_rows,
        cleaned_rows,
        removed_rows,
    ):
        if type(value) is not int or value < 0:
            return None

    if raw_rows == 0:
        return None

    if cleaned_rows + removed_rows != raw_rows:
        return None

    rows_label = translate(
        "field.rows",
        language,
    )

    share_label = translate(
        "field.share",
        language,
    )

    percentage_labels = [
        format_percentage(
            value / raw_rows * 100,
            language=language,
        )
        for value in (
            cleaned_rows,
            removed_rows,
        )
    ]

    figure = go.Figure(
        data=[
            go.Pie(
                labels=[
                    translate(
                        "chart.retained_rows",
                        language,
                    ),
                    translate(
                        "metric.removed_rows",
                        language,
                    ),
                ],
                values=[
                    cleaned_rows,
                    removed_rows,
                ],
                hole=0.55,
                sort=False,
                marker=dict(
                    colors=[
                        theme.chart_colors[0],
                        theme.chart_colors[2],
                    ],
                ),
                text=[
                    label if value > 0 else ""
                    for value, label in zip(
                        (cleaned_rows, removed_rows),
                        percentage_labels,
                        strict=True,
                    )
                ],
                customdata=percentage_labels,
                textinfo="text",
                textposition="outside",
                outsidetextfont=dict(color=theme.text),
                automargin=True,
                hovertemplate=(
                    "%{label}<br>"
                    f"{rows_label}: %{{value:,d}}<br>"
                    f"{share_label}: %{{customdata}}"
                    "<extra></extra>"
                ),
            )
        ]
    )

    figure.update_layout(
        separators="".join(get_number_separators(language)),
        height=340,
        showlegend=True,
        margin=dict(l=20, r=20, t=20, b=35),
        legend=dict(
            orientation="h",
        ),
    )

    _apply_chart_theme(figure, theme)
    return figure
