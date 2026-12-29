import pytest
import plotly.graph_objects as go

from frontend.charts import (
    build_monthly_revenue_chart,
    build_daily_revenue_chart,
    build_monthly_orders_chart,
    build_monthly_units_sold_chart,
    build_monthly_aov_chart,
    build_monthly_revenue_growth_chart,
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
