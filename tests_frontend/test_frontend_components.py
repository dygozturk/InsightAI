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
