"""Interactive Plotly charts for InsightAI."""

import plotly.graph_objects as go


CHART_COLOR = "#14B8A6"


def _build_monthly_bar_chart(
    records: object,
    value_key: str,
    label: str,
    value_format: str,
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
                marker_color=CHART_COLOR,
                hovertemplate=(
                    f"%{{x}}<br>{label}: "
                    f"%{{y:{value_format}}}"
                    "<extra></extra>"
                ),
            )
        ]
    )

    figure.update_layout(
        height=340,
        xaxis_title="Month",
        yaxis_title=label,
        showlegend=False,
        margin=dict(
            l=20,
            r=20,
            t=20,
            b=35,
        ),
    )

    figure.update_xaxes(
        type="category",
        categoryorder="array",
        categoryarray=months,
    )

    figure.update_yaxes(rangemode="tozero")

    return figure


def build_monthly_revenue_chart(
    records: object,
) -> go.Figure | None:
    """Build the monthly revenue chart."""

    return _build_monthly_bar_chart(
        records,
        "Revenue",
        "Revenue",
        ",.2f",
    )


def build_monthly_orders_chart(
    records: object,
) -> go.Figure | None:
    """Build the monthly orders chart."""

    return _build_monthly_bar_chart(
        records,
        "Orders",
        "Orders",
        ",d",
    )

def build_daily_revenue_chart(
    records: object,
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

    figure = go.Figure(
        data=[
            go.Scatter(
                x=dates,
                y=revenues,
                mode="lines+markers",
                line=dict(
                    color=CHART_COLOR,
                    width=2.5,
                ),
                marker=dict(size=6),
                hovertemplate=(
                    "%{x|%Y-%m-%d}<br>"
                    "Revenue: %{y:,.2f}"
                    "<extra></extra>"
                ),
            )
        ]
    )

    figure.update_layout(
        height=340,
        xaxis_title="Date",
        yaxis_title="Revenue",
        showlegend=False,
        margin=dict(
            l=20,
            r=20,
            t=20,
            b=35,
        ),
    )

    figure.update_xaxes(type="date")

    figure.update_yaxes(rangemode="tozero")

    return figure

def _build_ranking_chart(
    records: object,
    label_key: str,
    value_key: str,
    category_label: str,
    value_label: str,
    value_format: str,
    description_key: str | None = None,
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
        descriptions = [
            row.get(description_key) or "Not available"
            for row in records
        ]

        hovertemplate += "<br>Product: %{customdata}"

    hovertemplate += "<extra></extra>"

    figure = go.Figure(
        data=[
            go.Bar(
                x=values,
                y=labels,
                orientation="h",
                marker_color=CHART_COLOR,
                customdata=descriptions,
                hovertemplate=hovertemplate,
            )
        ]
    )

    figure.update_layout(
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

    return figure


def build_top_revenue_products_chart(
    records: object,
) -> go.Figure | None:
    """Build the top revenue products chart."""

    return _build_ranking_chart(
        records,
        "StockCode",
        "Revenue",
        "Stock Code",
        "Revenue",
        ",.2f",
        description_key="Description",
    )


def build_top_selling_products_chart(
    records: object,
) -> go.Figure | None:
    """Build the top selling products chart."""

    return _build_ranking_chart(
        records,
        "StockCode",
        "Quantity",
        "Stock Code",
        "Quantity",
        ",d",
        description_key="Description",
    )


def build_top_revenue_customers_chart(
    records: object,
) -> go.Figure | None:
    """Build the top revenue customers chart."""

    return _build_ranking_chart(
        records,
        "Customer ID",
        "Revenue",
        "Customer ID",
        "Revenue",
        ",.2f",
    )

def build_cleaning_distribution_chart(
    cleaning_metrics: object,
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

    figure = go.Figure(
        data=[
            go.Pie(
                labels=[
                    "Retained Rows",
                    "Removed Rows",
                ],
                values=[
                    cleaned_rows,
                    removed_rows,
                ],
                hole=0.55,
                sort=False,
                marker=dict(
                    colors=[
                        CHART_COLOR,
                        "#F59E0B",
                    ],
                ),
                textinfo="percent",
                hovertemplate=(
                    "%{label}<br>"
                    "Rows: %{value:,d}<br>"
                    "Share: %{percent}"
                    "<extra></extra>"
                ),
            )
        ]
    )

    figure.update_layout(
        height=340,
        showlegend=True,
        margin=dict(l=20, r=20, t=20, b=35),
        legend=dict(
            orientation="h",
        ),
    )

    return figure
