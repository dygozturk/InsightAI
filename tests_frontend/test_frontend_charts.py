import pytest
import plotly.graph_objects as go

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
    build_top_revenue_products_chart,
    build_top_selling_products_chart,
    build_top_revenue_customers_chart,
    build_cleaning_distribution_chart,
)

from frontend.theme import DARK_THEME, LIGHT_THEME


CHART_BUILDERS = [
    build_monthly_revenue_chart,
    build_daily_revenue_chart,
    build_monthly_orders_chart,
    build_monthly_units_sold_chart,
    build_monthly_aov_chart,
    build_monthly_revenue_growth_chart,
    build_top_revenue_products_chart,
    build_top_selling_products_chart,
    build_top_revenue_customers_chart,
]


@pytest.mark.parametrize("builder", CHART_BUILDERS)
@pytest.mark.parametrize("records", [None, [], {}])
def test_unavailable_chart_data(builder, records):
    assert builder(records) is None


@pytest.mark.parametrize(
    "builder,value_key,axis_title,value_format",
    [
        (
            build_monthly_revenue_chart,
            "Revenue",
            "Revenue",
            ",.2f",
        ),
        (
            build_monthly_orders_chart,
            "Orders",
            "Orders",
            ",d",
        ),
        (
            build_monthly_units_sold_chart,
            "Units",
            "Units Sold",
            ",d",
        ),
        (
            build_monthly_aov_chart,
            "AOV",
            "Average Order Value",
            ",.2f",
        ),
    ],
)
def test_monthly_bar_chart(
    builder,
    value_key,
    axis_title,
    value_format,
):
    records = [
        {"Month": "2010-02", value_key: 40},
        {"Month": "2009-12", value_key: 26},
        {"Month": "2010-01", value_key: 30},
    ]

    figure = builder(records)

    assert isinstance(figure, go.Figure)

    trace = figure.data[0]

    assert trace.type == "bar"

    assert list(trace.x) == [
        "2009-12",
        "2010-01",
        "2010-02",
    ]

    assert list(trace.y) == [26, 30, 40]

    assert figure.layout.xaxis.title.text == "Month"
    assert figure.layout.yaxis.title.text == axis_title
    assert figure.layout.xaxis.type == "category"
    assert figure.layout.yaxis.rangemode == "tozero"
    assert figure.layout.height == 230
    assert figure.layout.margin.l >= 60
    assert figure.layout.xaxis.automargin is True
    assert figure.layout.yaxis.automargin is True
    assert figure.layout.yaxis.title.standoff == 12

    assert f"%{{y:{value_format}}}" in (
        trace.hovertemplate
    )

    # Original data must not be modified.
    assert records[0]["Month"] == "2010-02"


@pytest.mark.parametrize("theme", [LIGHT_THEME, DARK_THEME])
def test_monthly_revenue_growth_chart(theme):
    records = [
        {"Month": "2010-05", "GrowthRate": -12.5,
         "GrowthStatus": "comparable", "IsComparable": True},
        {"Month": "2010-01", "GrowthRate": None,
         "GrowthStatus": "no_previous_month", "IsComparable": False},
        {"Month": "2010-03", "GrowthRate": 200.0,
         "GrowthStatus": "partial_period", "IsComparable": False},
        {"Month": "2010-02", "GrowthRate": 25.0,
         "GrowthStatus": "comparable", "IsComparable": True},
        {"Month": "2010-04", "GrowthRate": 0.0,
         "GrowthStatus": "comparable", "IsComparable": True},
    ]
    figure = build_monthly_revenue_growth_chart(records, theme=theme)
    trace = figure.data[0]

    assert trace.type == "bar"
    assert list(trace.x) == [
        "2010-01", "2010-02", "2010-03", "2010-04", "2010-05",
    ]
    assert list(trace.y) == [None, 25.0, None, 0.0, -12.5]
    assert trace.marker.color[1] == theme.chart_colors[0]
    assert trace.marker.color[-1] == theme.chart_colors[1]
    assert figure.layout.yaxis.ticksuffix == "%"
    assert "%{y:,.2f}%" in trace.hovertemplate
    assert figure.layout.yaxis.zeroline is True
    assert figure.layout.yaxis.rangemode == "tozero"
    assert figure.layout.height == 230
    assert figure.layout.paper_bgcolor == theme.surface
    assert figure.layout.yaxis.automargin is True
    assert records[0]["Month"] == "2010-05"

    # Zero is an actual observed comparison, unlike None.
    assert len(figure.data) == 2
    assert list(figure.data[1].x) == ["2010-04"]
    assert list(figure.data[1].y) == [0]


def test_monthly_revenue_growth_without_zero_marker():
    figure = build_monthly_revenue_growth_chart([
        {"Month": "2010-02", "GrowthRate": 12.5,
         "GrowthStatus": "comparable", "IsComparable": True},
    ])
    assert len(figure.data) == 1
    assert list(figure.data[0].y) == [12.5]


@pytest.mark.parametrize(
    "value,status,comparable",
    [
        (None, "no_previous_month", False),
        (21.0, "missing_previous_month", False),
        (None, "zero_previous_revenue", False),
        (75.0, "partial_period", False),
        (25.0, "partial_period", True),
        (25.0, "comparable", False),
        (None, "comparable", True),
        (True, "comparable", True),
        ("25", "comparable", True),
        (float("nan"), "comparable", True),
        (float("inf"), "comparable", True),
    ],
)
def test_growth_chart_omits_unusable_comparisons(value, status, comparable):
    assert build_monthly_revenue_growth_chart([
        {"Month": "2010-02", "GrowthRate": value,
         "GrowthStatus": status, "IsComparable": comparable},
    ]) is None


@pytest.mark.parametrize("records", [[None], [{}], [{"Month": ""}]])
def test_growth_chart_rejects_invalid_month_records(records):
    assert build_monthly_revenue_growth_chart(records) is None


@pytest.mark.parametrize("theme", [LIGHT_THEME, DARK_THEME])
def test_overview_revenue_area_preserves_observed_values_and_gaps(theme):
    records = [
        {"Month": "2025-04", "Revenue": 40.0},
        {"Month": "2025-01", "Revenue": 10.0},
        {"Month": "2025-03", "Revenue": 30.0},
    ]

    figure = build_overview_revenue_trend_chart(records, theme=theme)
    trace = figure.data[0]

    assert trace.type == "scatter"
    assert trace.mode == "lines+markers"
    assert trace.fill == "tozeroy"
    assert trace.connectgaps is False
    assert list(trace.x) == ["2025-01", None, "2025-03", "2025-04"]
    assert list(trace.y) == [10.0, None, 30.0, 40.0]
    assert trace.line.color == theme.chart_colors[0]
    assert figure.layout.height == 280
    assert figure.layout.paper_bgcolor == theme.surface


def test_overview_revenue_area_does_not_bridge_invalid_months():
    figure = build_overview_revenue_trend_chart([
        {"Month": "0000-01", "Revenue": 1.0},
        {"Month": "2025-01", "Revenue": 2.0},
        {"Month": "unknown", "Revenue": 3.0},
    ])

    assert list(figure.data[0].y) == [1.0, None, 2.0, None, 3.0]
    assert build_overview_revenue_trend_chart([]) is None


@pytest.mark.parametrize("records", [None, [], [None], [{}], [{"Month": ""}]])
def test_overview_mini_chart_rejects_missing_or_invalid_months(records):
    assert build_overview_mini_chart(records, build_monthly_orders_chart) is None


@pytest.mark.parametrize("theme", [LIGHT_THEME, DARK_THEME])
def test_overview_mini_chart_selects_six_recent_months(theme):
    records = [
        {"Month": f"2025-{month:02}", "Orders": month}
        for month in range(8, 0, -1)
    ]
    figure = build_overview_mini_chart(
        records, build_monthly_orders_chart, theme=theme,
    )
    assert figure.layout.height == 100
    assert list(figure.data[0].x) == [f"2025-{month:02}" for month in range(3, 9)]
    assert list(figure.data[0].y) == list(range(3, 9))
    assert list(figure.layout.xaxis.tickvals) == ["2025-03", "2025-05", "2025-08"]
    assert figure.layout.yaxis.showticklabels is False
    assert len(records) == 8
    assert figure.layout.paper_bgcolor == theme.surface


def test_overview_mini_growth_preserves_uncomparable_months_and_zero():
    records = [
        {
            "Month": "2025-01",
            "GrowthRate": None,
            "GrowthStatus": "no_previous_month",
            "IsComparable": False,
        },
        {
            "Month": "2025-02",
            "GrowthRate": 0.0,
            "GrowthStatus": "comparable",
            "IsComparable": True,
        },
        {
            "Month": "2025-03",
            "GrowthRate": None,
            "GrowthStatus": "partial_period",
            "IsComparable": False,
        },
    ]
    figure = build_overview_mini_chart(records, build_monthly_revenue_growth_chart)
    assert list(figure.data[0].y) == [None, 0.0, None]
    assert list(figure.data[1].x) == ["2025-02"]
    assert list(figure.layout.xaxis.tickvals) == [
        "2025-01", "2025-02", "2025-03",
    ]
    assert build_overview_mini_chart(
        [records[0]], build_monthly_revenue_growth_chart,
    ) is None


@pytest.mark.parametrize("theme", [LIGHT_THEME, DARK_THEME])
def test_chart_detail_restores_mini_axes_without_mutating_preview(theme):
    records = [
        {
            "Month": "2025-01", "GrowthRate": None,
            "GrowthStatus": "no_previous_month", "IsComparable": False,
        },
        {
            "Month": "2025-02", "GrowthRate": 0.0,
            "GrowthStatus": "comparable", "IsComparable": True,
        },
        {
            "Month": "2025-03", "GrowthRate": -15.5,
            "GrowthStatus": "comparable", "IsComparable": True,
        },
    ]
    preview = build_overview_mini_chart(
        records, build_monthly_revenue_growth_chart, theme=theme,
    )
    detail = build_chart_detail_figure(
        preview, axis_titles=("Month", "Revenue Growth"), show_all_months=True,
    )

    assert detail.layout.height == 390
    assert preview.layout.height == 100
    assert detail.layout.xaxis.title.text == "Month"
    assert detail.layout.yaxis.title.text == "Revenue Growth"
    assert detail.layout.yaxis.showgrid is True
    assert detail.layout.yaxis.showticklabels is True
    assert detail.layout.yaxis.ticksuffix == "%"
    assert preview.layout.yaxis.showticklabels is False
    assert list(detail.data[0].y) == [None, 0.0, -15.5]
    assert list(detail.data[1].x) == ["2025-02"]
    assert detail.layout.paper_bgcolor == theme.surface


def test_chart_detail_keeps_compact_product_preview_and_restores_axes():
    records = [
        {"StockCode": str(i), "Description": f"Product {i}", "Revenue": 20 - i}
        for i in range(8)
    ]
    preview = build_top_revenue_products_chart(records, compact=True)
    detail = build_chart_detail_figure(
        preview, axis_titles=("Revenue", "Product"),
    )
    assert detail.layout.xaxis.title.text == "Revenue"
    assert detail.layout.yaxis.title.text == "Product"
    assert list(detail.data[0].y) == [str(i) for i in range(5)]
    assert detail.layout.yaxis.ticktext == preview.layout.yaxis.ticktext
    assert detail.layout.xaxis.showticklabels is True
    assert preview.layout.xaxis.showticklabels is False
    assert len(records) == 8


def test_chart_detail_preserves_pie_data_and_legend():
    preview = build_cleaning_distribution_chart({
        "raw_rows": 100, "cleaned_rows": 90, "removed_rows": 10,
    })
    detail = build_chart_detail_figure(preview)
    assert detail.layout.height == 390
    assert detail.layout.showlegend is True
    assert list(detail.data[0].values) == [90, 10]
    assert detail.data[0].hole == preview.data[0].hole
    assert preview.layout.height == 340


def test_daily_revenue_chart():
    records = [
        {"Date": "2010-02-10", "Revenue": 40.0},
        {"Date": "2009-12-01", "Revenue": 26.0},
        {"Date": "2010-01-15", "Revenue": 30.0},
    ]

    figure = build_daily_revenue_chart(records)

    assert isinstance(figure, go.Figure)

    trace = figure.data[0]

    assert trace.type == "scatter"
    assert trace.mode == "lines+markers"

    assert list(trace.x) == [
        "2009-12-01",
        "2010-01-15",
        "2010-02-10",
    ]

    assert list(trace.y) == [26.0, 30.0, 40.0]

    assert figure.layout.xaxis.type == "date"
    assert figure.layout.yaxis.title.text == "Revenue"


def test_daily_revenue_single_record():
    figure = build_daily_revenue_chart([
        {
            "Date": "2009-12-01",
            "Revenue": 26.0,
        },
    ])

    assert len(figure.data[0].x) == 1
    assert list(figure.data[0].y) == [26.0]


@pytest.mark.parametrize(
    "builder,label_key,value_key,has_description",
    [
        (
            build_top_revenue_products_chart,
            "StockCode",
            "Revenue",
            True,
        ),
        (
            build_top_selling_products_chart,
            "StockCode",
            "Quantity",
            True,
        ),
        (
            build_top_revenue_customers_chart,
            "Customer ID",
            "Revenue",
            False,
        ),
    ],
)
def test_ranking_chart(
    builder,
    label_key,
    value_key,
    has_description,
):
    records = [
        {
            label_key: "002",
            value_key: 40,
            "Description": "Notebook",
        },
        {
            label_key: "001",
            value_key: 20,
            "Description": None,
        },
    ]

    figure = builder(records)

    assert isinstance(figure, go.Figure)

    trace = figure.data[0]

    assert trace.type == "bar"
    assert trace.orientation == "h"

    assert list(trace.x) == [40, 20]
    assert list(trace.y) == ["002", "001"]

    assert figure.layout.yaxis.type == "category"
    assert figure.layout.yaxis.autorange == "reversed"
    assert figure.layout.xaxis.rangemode == "tozero"

    if has_description:
        assert list(trace.customdata) == [
            "Notebook",
            "Not available",
        ]

        assert "%{customdata}" in trace.hovertemplate

    else:
        assert trace.customdata is None
        assert "Product:" not in trace.hovertemplate


@pytest.mark.parametrize(
    "builder,value_key",
    [
        (build_top_revenue_products_chart, "Revenue"),
        (build_top_selling_products_chart, "Quantity"),
    ],
)
def test_product_rankings_show_names_and_keep_stock_codes(builder, value_key):
    records = [
        {"StockCode": "001", "Description": "Notebook", value_key: 30},
        {"StockCode": "002", "Description": "Notebook", value_key: 20},
        {"StockCode": "003", "Description": "  ", value_key: 10},
        {
            "StockCode": "004",
            "Description": "A rather long product description",
            value_key: 5,
        },
        {"StockCode": "005", "Description": "A & B", value_key: 1},
    ]

    figure = builder(records)
    trace = figure.data[0]

    assert list(trace.y) == ["001", "002", "003", "004", "005"]
    assert list(figure.layout.yaxis.tickvals) == list(trace.y)
    assert list(figure.layout.yaxis.ticktext) == [
        "Notebook · 001",
        "Notebook · 002",
        "003",
        "A rather long product… · 004",
        "A &amp; B · 005",
    ]
    assert trace.customdata[3] == "A rather long product description"
    assert figure.layout.yaxis.title.text == "Product"


@pytest.mark.parametrize("theme", [LIGHT_THEME, DARK_THEME])
@pytest.mark.parametrize(
    "builder,value_key",
    [
        (build_top_revenue_products_chart, "Revenue"),
        (build_top_selling_products_chart, "Quantity"),
    ],
)
def test_overview_product_preview_is_compact_and_does_not_mutate_data(
    theme, builder, value_key,
):
    records = [
        {
            "StockCode": f"{index:03}",
            "Description": f"Product {index}",
            value_key: 100 - index,
        }
        for index in range(8)
    ]

    preview = builder(
        records, compact=True, theme=theme,
    )
    full = builder(records, theme=theme)

    assert preview.layout.height == 180
    assert list(preview.data[0].y) == [f"{index:03}" for index in range(5)]
    assert len(full.data[0].y) == len(records) == 8
    assert list(full.data[0].x) == [100 - index for index in range(8)]
    assert preview.layout.paper_bgcolor == theme.surface


def test_ranking_chart_dynamic_height():
    records = [
        {
            "Customer ID": str(index),
            "Revenue": 100 - index,
        }
        for index in range(10)
    ]

    figure = build_top_revenue_customers_chart(
        records
    )

    assert figure.layout.height == 420
    assert len(figure.data[0].x) == 10

@pytest.mark.parametrize(
    "metrics",
    [
        None,
        [],
        {},
        {
            "raw_rows": 6,
            "cleaned_rows": 3,
        },
        {
            "raw_rows": True,
            "cleaned_rows": 1,
            "removed_rows": 0,
        },
        {
            "raw_rows": 6,
            "cleaned_rows": 3.0,
            "removed_rows": 3,
        },
        {
            "raw_rows": 6,
            "cleaned_rows": 3,
            "removed_rows": "3",
        },
        {
            "raw_rows": 6,
            "cleaned_rows": -1,
            "removed_rows": 7,
        },
        {
            "raw_rows": 0,
            "cleaned_rows": 0,
            "removed_rows": 0,
        },
        {
            "raw_rows": 6,
            "cleaned_rows": 3,
            "removed_rows": 2,
        },
    ],
)
def test_cleaning_distribution_rejects_invalid_metrics(
    metrics,
):
    assert build_cleaning_distribution_chart(
        metrics
    ) is None


@pytest.mark.parametrize(
    "raw_rows, cleaned_rows, removed_rows",
    [
        (6, 3, 3),
        (4, 4, 0),
        (3, 0, 3),
        (10000, 9703, 297),
    ],
)
def test_cleaning_distribution_chart(
    raw_rows,
    cleaned_rows,
    removed_rows,
):
    metrics = {
        "raw_rows": raw_rows,
        "cleaned_rows": cleaned_rows,
        "removed_rows": removed_rows,
    }

    figure = build_cleaning_distribution_chart(metrics)

    assert figure is not None
    assert len(figure.data) == 1

    trace = figure.data[0]

    assert trace.type == "pie"
    assert trace.hole == 0.55

    assert list(trace.labels) == [
        "Retained Rows",
        "Removed Rows",
    ]

    assert list(trace.values) == [
        cleaned_rows,
        removed_rows,
    ]

    assert trace.sort is False
    assert figure.layout.showlegend is True


@pytest.mark.parametrize("theme", [LIGHT_THEME, DARK_THEME])
@pytest.mark.parametrize(
    ("builder", "records", "color_index"),
    [
        (
            build_monthly_revenue_chart,
            [{"Month": "2010-01", "Revenue": 20.0}],
            0,
        ),
        (
            build_monthly_orders_chart,
            [{"Month": "2010-01", "Orders": 2}],
            1,
        ),
        (
            build_monthly_units_sold_chart,
            [{"Month": "2010-01", "Units": 3}],
            2,
        ),
        (
            build_monthly_aov_chart,
            [{"Month": "2010-01", "AOV": 13.0}],
            3,
        ),
        (
            build_daily_revenue_chart,
            [{"Date": "2010-01-01", "Revenue": 20.0}],
            0,
        ),
        (
            build_top_revenue_products_chart,
            [{"StockCode": "001", "Revenue": 20.0}],
            0,
        ),
        (
            build_top_selling_products_chart,
            [{"StockCode": "001", "Quantity": 2}],
            2,
        ),
        (
            build_top_revenue_customers_chart,
            [{"Customer ID": "001", "Revenue": 20.0}],
            0,
        ),
        (
            build_cleaning_distribution_chart,
            {"raw_rows": 4, "cleaned_rows": 3, "removed_rows": 1},
            None,
        ),
    ],
)
def test_chart_uses_selected_theme(
    theme, builder, records, color_index,
):
    figure = builder(records, theme=theme)
    trace = figure.data[0]

    assert figure.layout.paper_bgcolor == theme.surface
    assert figure.layout.plot_bgcolor == theme.surface
    assert figure.layout.font.color == theme.text
    assert tuple(figure.layout.colorway) == theme.chart_colors
    assert figure.layout.hoverlabel.bgcolor == theme.surface
    assert figure.layout.hoverlabel.bordercolor == theme.border
    assert figure.layout.hoverlabel.font.color == theme.text
    assert figure.layout.legend.font.color == theme.text

    if trace.type == "pie":
        assert tuple(trace.marker.colors) == (
            theme.chart_colors[0],
            theme.chart_colors[2],
        )
        assert trace.outsidetextfont.color == theme.text
    else:
        color = (
            trace.line.color
            if trace.type == "scatter"
            else trace.marker.color
        )
        assert color == theme.chart_colors[color_index]
        assert figure.layout.xaxis.gridcolor == theme.border
        assert figure.layout.yaxis.gridcolor == theme.border
        assert figure.layout.xaxis.tickfont.color == theme.muted_text
        assert figure.layout.yaxis.title.font.color == theme.text


@pytest.mark.parametrize(
    ("count", "expected_step"),
    [(0, 1), (2, 1), (100_000, 20_000)],
)
def test_count_axes_have_integer_ticks(count, expected_step):
    monthly = build_monthly_orders_chart(
        [{"Month": "2010-01", "Orders": count}],
    )
    ranking = build_top_selling_products_chart(
        [{"StockCode": "001", "Quantity": count}],
    )
    monthly_units = build_monthly_units_sold_chart(
        [{"Month": "2010-01", "Units": count}],
    )

    for axis in (
        monthly.layout.yaxis,
        monthly_units.layout.yaxis,
        ranking.layout.xaxis,
    ):
        assert axis.tickmode == "linear"
        assert axis.tick0 == 0
        assert axis.dtick == expected_step
        assert axis.tickformat == ",d"


@pytest.mark.parametrize(
    ("cleaned", "removed", "expected_text"),
    [
        (4, 0, ("100.00%", "")),
        (0, 4, ("", "100.00%")),
        (3, 1, ("75.00%", "25.00%")),
    ],
)
def test_cleaning_distribution_hides_zero_slice_label(
    cleaned, removed, expected_text,
):
    figure = build_cleaning_distribution_chart(
        {
            "raw_rows": 4,
            "cleaned_rows": cleaned,
            "removed_rows": removed,
        }
    )
    trace = figure.data[0]

    assert tuple(trace.text) == expected_text

    assert tuple(trace.customdata) == (
        f"{cleaned / 4 * 100:.2f}%",
        f"{removed / 4 * 100:.2f}%",
    )
    assert "%{customdata}" in trace.hovertemplate


@pytest.mark.parametrize("metrics", [
    {},
    {"total_customers": 4, "single_purchase_customers": None, "repeat_customers": 4},
    {"total_customers": 4, "single_purchase_customers": True, "repeat_customers": 3},
    {"total_customers": 4, "single_purchase_customers": -1, "repeat_customers": 5},
    {"total_customers": 0, "single_purchase_customers": 0, "repeat_customers": 0},
    {"total_customers": 4, "single_purchase_customers": 1, "repeat_customers": 2},
])
def test_customer_distribution_rejects_unavailable_or_inconsistent_counts(metrics):
    from frontend.charts import build_customer_distribution_chart

    assert build_customer_distribution_chart(metrics) is None


@pytest.mark.parametrize("theme", [LIGHT_THEME, DARK_THEME])
@pytest.mark.parametrize("language", ["en", "tr", "de", "fr", "it"])
def test_customer_distribution_uses_actual_counts_and_localized_legend(theme, language):
    from frontend.charts import build_customer_distribution_chart
    from frontend.formatters import format_number, format_percentage
    from frontend.i18n import translate

    figure = build_customer_distribution_chart(
        {
            "total_customers": 150,
            "single_purchase_customers": 20,
            "repeat_customers": 130,
            # Deliberately different rate: the chart trusts the exact counts.
            "repeat_customer_rate": 1,
        },
        language,
        theme=theme,
    )
    trace = figure.data[0]
    assert trace.type == "pie"
    assert trace.hole == 0.64
    assert trace.sort is False
    assert list(trace.values) == [20, 130]
    assert list(trace.marker.colors) == [theme.chart_colors[0], theme.chart_colors[3]]
    assert figure.layout.paper_bgcolor == theme.surface
    for index, (key, count) in enumerate(zip(
        ("overview.customer_one_time", "overview.customer_repeat"),
        (20, 130),
        strict=True,
    )):
        assert trace.labels[index] == (
            f"{translate(key, language)}: {format_number(count, 0, language=language)}"
            f" ({format_percentage(count / 150 * 100, 2, language=language)})"
        )
        assert translate(key, language) != key
    assert figure.layout.annotations[0].text.startswith("<b>150</b>")
    detail = build_chart_detail_figure(figure)
    assert detail.layout.height == 390
    assert list(detail.data[0].values) == [20, 130]
    assert detail.layout.annotations[0].text == figure.layout.annotations[0].text
    assert figure.layout.height == 235


@pytest.mark.parametrize("counts", [(5, 0), (0, 5)])
def test_customer_distribution_accepts_zero_for_one_segment(counts):
    from frontend.charts import build_customer_distribution_chart

    figure = build_customer_distribution_chart({
        "total_customers": 5,
        "single_purchase_customers": counts[0],
        "repeat_customers": counts[1],
    })
    assert list(figure.data[0].values) == list(counts)
