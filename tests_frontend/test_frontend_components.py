from unittest.mock import Mock

import pytest

from frontend import components
from frontend.components import render_sales_kpis


@pytest.mark.parametrize(
    "sales_metrics,expected_values",
    [
        (
            {
                "total_revenue": 200614.62,
                "total_orders": 365,
                "total_units_sold": 111088,
                "average_order_value": 549.63,
            },
            [
                "200,614.62",
                "365",
                "111,088",
                "549.63",
            ],
        ),
        (
            {},
            ["—", "—", "—", "—"],
        ),
        (
            {
                "total_revenue": 0,
                "total_orders": 0,
                "total_units_sold": None,
                "average_order_value": float("nan"),
            },
            ["0.00", "0", "—", "—"],
        ),
    ],
)
def test_render_sales_kpis(
    monkeypatch,
    sales_metrics,
    expected_values,
):
    mock_columns = [Mock() for _ in range(4)]

    columns_function = Mock(
        return_value=mock_columns,
    )

    monkeypatch.setattr(
        components.st,
        "columns",
        columns_function,
    )

    render_sales_kpis(sales_metrics)

    columns_function.assert_called_once_with(4)

    expected_labels = [
        "Total Revenue",
        "Total Orders",
        "Units Sold",
        "Average Order Value",
    ]

    for column, label, value in zip(
        mock_columns,
        expected_labels,
        expected_values,
        strict=True,
    ):
        column.metric.assert_called_once_with(
            label=label,
            value=value,
            border=True,
        )

@pytest.fixture
def mock_chart_ui(monkeypatch):
    ui = Mock()

    monkeypatch.setattr(
        components,
        "st",
        ui,
    )

    return ui


@pytest.mark.parametrize(
    "renderer,data_key,records,title,empty_message",
    [
        (
            components.render_monthly_revenue,
            "monthly_revenue",
            [
                {"Month": "2009-12", "Revenue": 26.0},
            ],
            "Monthly Revenue",
            "Monthly revenue data is unavailable.",
        ),
        (
            components.render_daily_revenue,
            "daily_revenue",
            [
                {"Date": "2009-12-01", "Revenue": 26.0},
            ],
            "Daily Revenue",
            "Daily revenue data is unavailable.",
        ),
        (
            components.render_monthly_orders,
            "monthly_orders",
            [
                {"Month": "2009-12", "Orders": 2},
            ],
            "Monthly Orders",
            "Monthly orders data is unavailable.",
        ),
    ],
)
@pytest.mark.parametrize("has_data", [True, False])
def test_render_time_series_chart(
    mock_chart_ui,
    renderer,
    data_key,
    records,
    title,
    empty_message,
    has_data,
):
    sales_metrics = (
        {data_key: records}
        if has_data
        else {}
    )

    renderer(sales_metrics)

    mock_chart_ui.subheader.assert_called_once_with(
        title
    )

    if has_data:
        mock_chart_ui.plotly_chart.assert_called_once()

        call = mock_chart_ui.plotly_chart.call_args

        figure = call.args[0]

        assert len(figure.data) == 1
        assert call.kwargs["key"] == f"{data_key}_chart"
        assert call.kwargs["width"] == "stretch"

        assert call.kwargs["config"] == {
            "displaylogo": False,
        }

        mock_chart_ui.caption.assert_called_once()
        mock_chart_ui.info.assert_not_called()

    else:
        mock_chart_ui.info.assert_called_once_with(
            empty_message
        )

        mock_chart_ui.plotly_chart.assert_not_called()
        mock_chart_ui.caption.assert_not_called()


@pytest.mark.parametrize(
    "available_keys",
    [
        (
            "top_revenue_products",
            "top_selling_products",
            "top_revenue_customers",
        ),
        (),
        ("top_revenue_products",),
    ],
)
def test_render_rankings(
    mock_chart_ui,
    available_keys,
):
    ranking_data = {
        "top_revenue_products": [
            {
                "StockCode": "85051",
                "Description": "Bag",
                "Revenue": 40.0,
            },
        ],
        "top_selling_products": [
            {
                "StockCode": "85050",
                "Description": "Book",
                "Quantity": 3,
            },
        ],
        "top_revenue_customers": [
            {
                "Customer ID": "104",
                "Revenue": 40.0,
            },
        ],
    }

    sales_metrics = {
        key: ranking_data[key]
        for key in available_keys
    }

    components.render_rankings(sales_metrics)

    titles = [
        call.args[0]
        for call in mock_chart_ui.subheader.call_args_list
    ]

    assert titles == [
        "Top Revenue Products",
        "Top Selling Products",
        "Top Revenue Customers",
    ]

    chart_calls = (
        mock_chart_ui.plotly_chart.call_args_list
    )

    assert len(chart_calls) == len(available_keys)

    assert [
        call.kwargs["key"]
        for call in chart_calls
    ] == [
        f"{key}_chart"
        for key in available_keys
    ]

    assert mock_chart_ui.info.call_count == (
        3 - len(available_keys)
    )

    for call in chart_calls:
        assert len(call.args[0].data) == 1
        assert call.kwargs["width"] == "stretch"
        assert call.kwargs["config"] == {
            "displaylogo": False,
        }
