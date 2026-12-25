import pytest
import plotly.graph_objects as go

from frontend.charts import (
    build_monthly_revenue_chart,
    build_daily_revenue_chart,
    build_monthly_orders_chart,
    build_top_revenue_products_chart,
    build_top_selling_products_chart,
    build_top_revenue_customers_chart,
    build_cleaning_distribution_chart,
)


CHART_BUILDERS = [
    build_monthly_revenue_chart,
    build_daily_revenue_chart,
    build_monthly_orders_chart,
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

    assert f"%{{y:{value_format}}}" in (
        trace.hovertemplate
    )

    # Original data must not be modified.
    assert records[0]["Month"] == "2010-02"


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
