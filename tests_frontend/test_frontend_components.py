from unittest.mock import MagicMock, Mock

import pytest

from frontend import components
from frontend.components import render_sales_kpis
from frontend.theme import DARK_THEME, LIGHT_THEME


EXPECTED_SALES_ICONS = (
    ":material/payments:",
    ":material/shopping_cart:",
    ":material/inventory_2:",
    ":material/receipt_long:",
)

EXPECTED_SECONDARY_ICONS = (
    ":material/groups:",
    ":material/repeat:",
    ":material/shopping_basket:",
    ":material/account_balance_wallet:",
)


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

    for column, label, value, icon in zip(
        mock_columns,
        expected_labels,
        expected_values,
        EXPECTED_SALES_ICONS,
        strict=True,
    ):
        column.metric.assert_called_once_with(
            label=label,
            value=value,
            border=True,
            icon=icon,
        )


@pytest.mark.parametrize("language", ["en", "tr", "de", "fr", "it"])
def test_sales_kpi_icons_are_language_independent(monkeypatch, language):
    columns = [Mock() for _ in range(4)]
    monkeypatch.setattr(components.st, "columns", Mock(return_value=columns))

    render_sales_kpis({}, language=language)

    label_keys = (
        "metric.total_revenue",
        "metric.total_orders",
        "metric.total_units_sold",
        "metric.average_order_value",
    )
    for column, label_key, icon in zip(
        columns, label_keys, EXPECTED_SALES_ICONS, strict=True,
    ):
        column.metric.assert_called_once_with(
            label=components.translate(label_key, language),
            value="—",
            border=True,
            icon=icon,
        )


@pytest.mark.parametrize(
    "metrics,expected_values",
    [
        (
            {
                "total_customers": 1200,
                "repeat_customer_rate": 25.5,
                "average_items_per_order": 2.25,
                "average_revenue_per_customer": 40.5,
            },
            ["1,200", "25.50%", "2.25", "40.50"],
        ),
        ({}, ["—", "—", "—", "—"]),
        (
            {
                "total_customers": 0,
                "repeat_customer_rate": 0,
                "average_items_per_order": None,
                "average_revenue_per_customer": float("nan"),
            },
            ["0", "0.00%", "—", "—"],
        ),
    ],
)
def test_render_overview_secondary_kpis(
    monkeypatch,
    metrics,
    expected_values,
):
    columns = [Mock() for _ in range(4)]
    mock_columns = Mock(return_value=columns)
    monkeypatch.setattr(components.st, "columns", mock_columns)

    components.render_overview_secondary_kpis(metrics)

    mock_columns.assert_called_once_with(4)
    expected_labels = [
        "Total Customers",
        "Repeat Purchase Rate",
        "Average Items per Order",
        "Revenue per Customer",
    ]

    for column, label, value, icon in zip(
        columns, expected_labels, expected_values,
        EXPECTED_SECONDARY_ICONS, strict=True,
    ):
        column.metric.assert_called_once_with(
            label=label, value=value, border=True, icon=icon,
        )


@pytest.mark.parametrize(
    "language,expected_labels",
    [
        ("en", ["Total Customers", "Repeat Purchase Rate",
                "Average Items per Order", "Revenue per Customer"]),
        ("tr", ["Toplam Müşteri", "Tekrar Alışveriş Oranı",
                "Sipariş Başına Ortalama Ürün", "Müşteri Başına Gelir"]),
        ("de", ["Kunden insgesamt", "Wiederkaufrate",
                "Artikel pro Bestellung", "Umsatz pro Kunde"]),
        ("fr", ["Nombre de clients", "Taux de réachat",
                "Articles par commande", "Revenu par client"]),
        ("it", ["Clienti totali", "Tasso di riacquisto",
                "Articoli per ordine", "Ricavo per cliente"]),
    ],
)
def test_overview_secondary_kpis_are_localized(
    monkeypatch,
    language,
    expected_labels,
):
    columns = [Mock() for _ in range(4)]
    monkeypatch.setattr(components.st, "columns", Mock(return_value=columns))

    components.render_overview_secondary_kpis({}, language=language)

    for column, label, icon in zip(
        columns, expected_labels, EXPECTED_SECONDARY_ICONS, strict=True,
    ):
        column.metric.assert_called_once_with(
            label=label, value="—", border=True, icon=icon,
        )


@pytest.fixture
def mock_chart_ui(monkeypatch):
    ui = MagicMock()
    ui.button.return_value = False
    ui.dialog.side_effect = lambda *args, **kwargs: lambda function: function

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
        (
            components.render_monthly_units_sold,
            "monthly_units_sold",
            [{"Month": "2009-12", "Units": 4}],
            "Monthly Units Sold",
            "Monthly units-sold data is unavailable.",
        ),
        (
            components.render_monthly_aov,
            "monthly_aov",
            [{"Month": "2009-12", "AOV": 13.0}],
            "Monthly Average Order Value",
            "Monthly average order value data is unavailable.",
        ),
    ],
)
@pytest.mark.parametrize("has_data", [True, False])
@pytest.mark.parametrize("theme", [LIGHT_THEME, DARK_THEME])
def test_render_time_series_chart(
    mock_chart_ui,
    renderer,
    data_key,
    records,
    title,
    empty_message,
    has_data,
    theme,
):
    sales_metrics = (
        {data_key: records}
        if has_data
        else {}
    )

    renderer(sales_metrics, theme=theme)

    mock_chart_ui.subheader.assert_called_once_with(
        title
    )

    if has_data:
        mock_chart_ui.plotly_chart.assert_called_once()

        call = mock_chart_ui.plotly_chart.call_args

        figure = call.args[0]

        assert len(figure.data) == 1
        assert figure.layout.paper_bgcolor == theme.surface
        assert call.kwargs["theme"] is None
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


@pytest.mark.parametrize("has_comparable_data", [True, False])
@pytest.mark.parametrize("theme", [LIGHT_THEME, DARK_THEME])
def test_render_monthly_revenue_growth(mock_chart_ui, has_comparable_data, theme):
    data = {
        "monthly_revenue_growth": [
            {
                "Month": "2010-02",
                "GrowthRate": 25.0,
                "GrowthStatus": "comparable" if has_comparable_data else "partial_period",
                "IsComparable": has_comparable_data,
            }
        ]
    }
    components.render_monthly_revenue_growth(data, theme=theme)
    mock_chart_ui.subheader.assert_called_once_with("Monthly Revenue Growth")
    mock_chart_ui.caption.assert_called_once_with(
        "Only comparable months are plotted. Other periods are excluded, not zero."
    )
    if has_comparable_data:
        mock_chart_ui.plotly_chart.assert_called_once()
        call = mock_chart_ui.plotly_chart.call_args
        assert call.kwargs["key"] == "monthly_revenue_growth_chart"
        assert call.args[0].layout.paper_bgcolor == theme.surface
        mock_chart_ui.info.assert_not_called()
    else:
        mock_chart_ui.plotly_chart.assert_not_called()
        mock_chart_ui.info.assert_called_once_with(
            "No comparable monthly revenue growth data is available."
        )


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
@pytest.mark.parametrize("theme", [LIGHT_THEME, DARK_THEME])
def test_render_rankings(
    mock_chart_ui,
    available_keys,
    theme,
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

    components.render_rankings(sales_metrics, theme=theme)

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
        assert call.args[0].layout.paper_bgcolor == theme.surface
        assert call.kwargs["theme"] is None
        assert call.kwargs["width"] == "stretch"
        assert call.kwargs["config"] == {
            "displaylogo": False,
        }

@pytest.mark.parametrize(
    "renderer,data_key,value_key,value",
    [
        (components.render_top_revenue_products, "top_revenue_products", "Revenue", 25.0),
        (components.render_top_selling_products, "top_selling_products", "Quantity", 2),
    ],
)
@pytest.mark.parametrize("has_data", [True, False])
def test_render_compact_product_preview(
    mock_chart_ui, renderer, data_key, value_key, value, has_data,
):
    records = [
        {"StockCode": "001", "Description": "Notebook", value_key: value},
    ] if has_data else []
    renderer({data_key: records}, compact=True)

    if records:
        figure = mock_chart_ui.plotly_chart.call_args.args[0]
        assert figure.layout.height == 180
        mock_chart_ui.caption.assert_called_once_with(
            "Up to 5 products. Full ranking in Product Analysis."
        )
    else:
        mock_chart_ui.plotly_chart.assert_not_called()
        mock_chart_ui.caption.assert_not_called()


@pytest.mark.parametrize("records", [[], [{"Month": "2025-01", "Revenue": 25.0}]])
def test_render_overview_revenue_trend(mock_chart_ui, records):
    components.render_overview_revenue_trend({"monthly_revenue": records})

    mock_chart_ui.subheader.assert_called_once_with("Monthly Revenue Trend")
    if records:
        assert mock_chart_ui.plotly_chart.call_args.args[0].layout.height == 280
        mock_chart_ui.caption.assert_called_once()
    else:
        mock_chart_ui.info.assert_called_once()
        mock_chart_ui.plotly_chart.assert_not_called()


@pytest.mark.parametrize(
    "data_key,records,title,summary",
    [
        (
            "monthly_orders", [{"Month": "2025-02", "Orders": 12}],
            "Monthly Orders", "**12** · 2025-02",
        ),
        (
            "monthly_units_sold", [{"Month": "2025-02", "Units": 30}],
            "Units Sold", "**30** · 2025-02",
        ),
        (
            "monthly_aov", [{"Month": "2025-02", "AOV": 25.0}],
            "Average Order Value", "**25.00** · 2025-02",
        ),
        (
            "monthly_revenue_growth",
            [{
                "Month": "2025-02", "GrowthRate": 15.0,
                "GrowthStatus": "comparable", "IsComparable": True,
            }],
            "Revenue Growth", "**15.00%** · 2025-02",
        ),
        (
            "monthly_revenue_growth",
            [
                {
                    "Month": "2025-02", "GrowthRate": 15.0,
                    "GrowthStatus": "comparable", "IsComparable": True,
                },
                {
                    "Month": "2025-03", "GrowthRate": None,
                    "GrowthStatus": "partial_period", "IsComparable": False,
                },
            ],
            "Revenue Growth", "**—** · 2025-03",
        ),
        ("monthly_orders", [], "Monthly Orders", None),
    ],
)
def test_render_overview_mini_trend(mock_chart_ui, data_key, records, title, summary):
    components.render_overview_mini_trend({data_key: records}, data_key)
    mock_chart_ui.subheader.assert_called_once_with(title)

    if summary is None:
        mock_chart_ui.info.assert_called_once()
        mock_chart_ui.plotly_chart.assert_not_called()
    else:
        mock_chart_ui.markdown.assert_called_once_with(summary)
        assert mock_chart_ui.plotly_chart.call_args.args[0].layout.height == 100
        mock_chart_ui.info.assert_not_called()


@pytest.mark.parametrize("theme", [LIGHT_THEME, DARK_THEME])
def test_expand_mini_chart_opens_detail_with_titles_and_same_values(
    mock_chart_ui, theme,
):
    mock_chart_ui.button.return_value = True
    records = [
        {"Month": f"2025-{month:02}", "AOV": month + 0.5}
        for month in range(1, 9)
    ]

    components.render_overview_mini_trend(
        {"monthly_aov": records}, "monthly_aov", theme=theme,
    )

    mock_chart_ui.dialog.assert_called_once_with(
        "Average Order Value", width="medium",
    )
    mock_chart_ui.button.assert_called_once_with(
        "Expand chart", icon=":material/open_in_full:",
        key="expand_monthly_aov_chart", help="Expand chart",
        type="tertiary", width="stretch", size="small", wrap=False,
    )
    calls = {
        call.kwargs["key"]: call.args[0]
        for call in mock_chart_ui.plotly_chart.call_args_list
    }
    preview = calls["monthly_aov_chart"]
    expanded = calls["monthly_aov_chart_detail"]

    assert preview.layout.height == 100
    assert expanded.layout.height == 390
    assert expanded.layout.yaxis.title.text == "Average Order Value"
    assert expanded.layout.xaxis.title.text == "Month"
    assert expanded.layout.yaxis.showticklabels is True
    assert list(expanded.layout.xaxis.tickvals) == [
        f"2025-{month:02}" for month in range(3, 9)
    ]
    assert list(expanded.data[0].y) == list(preview.data[0].y)
    assert preview.layout.yaxis.showticklabels is False
    assert expanded.layout.paper_bgcolor == theme.surface
    mock_chart_ui.caption.assert_called_once_with(
        "Shows up to the six most recent months in the dataset."
    )


def test_expand_regular_chart_keeps_original_axes_and_caption(mock_chart_ui):
    mock_chart_ui.button.return_value = True
    components.render_monthly_revenue({
        "monthly_revenue": [{"Month": "2025-01", "Revenue": 120.0}]
    })

    mock_chart_ui.dialog.assert_called_once_with("Monthly Revenue", width="medium")
    calls = {
        call.kwargs["key"]: call.args[0]
        for call in mock_chart_ui.plotly_chart.call_args_list
    }
    assert calls["monthly_revenue_chart"].layout.height == 230
    detail = calls["monthly_revenue_chart_detail"]
    assert detail.layout.height == 390
    assert detail.layout.xaxis.title.text == "Month"
    assert detail.layout.yaxis.title.text == "Revenue"
    assert mock_chart_ui.caption.call_count == 2


def test_missing_chart_has_no_detail_button(mock_chart_ui):
    components.render_monthly_orders({"monthly_orders": []})
    mock_chart_ui.button.assert_not_called()
    mock_chart_ui.dialog.assert_not_called()


@pytest.mark.parametrize("theme", [LIGHT_THEME, DARK_THEME])
def test_render_data_quality_complete(mock_chart_ui, theme):
    ui = mock_chart_ui
    metric_columns = []

    def create_columns(count):
        columns = [Mock() for _ in range(count)]
        metric_columns.extend(columns)
        return columns

    ui.columns.side_effect = create_columns

    report = {
        "quality_metrics": {
            "total_rows": 6,
            "total_columns": 10,
            "missing_values": 1,
            "duplicate_rows": 1,
            "invalid_quantity": 1,
            "invalid_price": 1,
        },
        "cleaning_metrics": {
            "raw_rows": 6,
            "cleaned_rows": 3,
            "removed_rows": 3,
            "retention_rate": 50.0,
            "remaining_duplicates": 0,
            "remaining_missing_customers": 1,
        },
    }

    components.render_data_quality(report, theme=theme)

    expected_metrics = [
        ("Total Rows", "6"),
        ("Analyzed Columns", "10"),
        ("Missing Values", "1"),
        ("Duplicate Rows", "1"),
        ("Invalid Quantity", "1"),
        ("Invalid Price", "1"),
        ("Raw Rows", "6"),
        ("Cleaned Rows", "3"),
        ("Removed Rows", "3"),
        ("Retention Rate", "50.00%"),
        ("Remaining Duplicates", "0"),
        ("Missing Customers", "1"),
    ]

    assert len(metric_columns) == 12

    for column, (label, value) in zip(
        metric_columns,
        expected_metrics,
        strict=True,
    ):
        column.metric.assert_called_once_with(
            label=label,
            value=value,
            border=True,
        )

    assert [
        call.args[0]
        for call in ui.columns.call_args_list
    ] == [3, 3, 4, 2]

    ui.plotly_chart.assert_called_once()
    assert (
        ui.plotly_chart.call_args.args[0].layout.paper_bgcolor
        == theme.surface
    )
    assert ui.plotly_chart.call_args.kwargs["theme"] is None
    assert (
        ui.plotly_chart.call_args.kwargs["key"]
        == "cleaning_distribution_chart"
    )

    ui.info.assert_not_called()


def test_render_data_quality_missing_metrics(mock_chart_ui):
    ui = mock_chart_ui

    components.render_data_quality({})

    ui.info.assert_any_call(
        "Data quality metrics are unavailable."
    )

    ui.info.assert_any_call(
        "Cleaning metrics are unavailable."
    )

    assert ui.info.call_count == 2

    ui.columns.assert_not_called()
    ui.plotly_chart.assert_not_called()


def test_render_data_quality_incomplete_metrics(mock_chart_ui):
    ui = mock_chart_ui
    metric_columns = []

    def create_columns(count):
        columns = [Mock() for _ in range(count)]
        metric_columns.extend(columns)
        return columns

    ui.columns.side_effect = create_columns

    report = {
        "quality_metrics": {},
        "cleaning_metrics": {},
    }

    components.render_data_quality(report)

    assert len(metric_columns) == 12

    for column in metric_columns:
        assert (
            column.metric.call_args.kwargs["value"]
            == "—"
        )

    ui.info.assert_called_once_with(
        "Row retention data is unavailable."
    )

    ui.plotly_chart.assert_not_called()


@pytest.mark.parametrize("has_data", [False, True])
@pytest.mark.parametrize("theme", [LIGHT_THEME, DARK_THEME])
def test_render_customer_distribution(mock_chart_ui, has_data, theme):
    metrics = {
        "total_customers": 10,
        "single_purchase_customers": 8,
        "repeat_customers": 2,
    } if has_data else {}
    components.render_customer_distribution(metrics, theme=theme)

    mock_chart_ui.subheader.assert_called_once_with("Customer Distribution")
    if has_data:
        call = mock_chart_ui.plotly_chart.call_args
        assert call.kwargs["key"] == "overview_customer_distribution_chart"
        assert list(call.args[0].data[0].values) == [8, 2]
        assert call.args[0].layout.paper_bgcolor == theme.surface
        mock_chart_ui.info.assert_not_called()
        mock_chart_ui.caption.assert_called_once()
    else:
        mock_chart_ui.info.assert_called_once_with(
            "Customer distribution data is unavailable."
        )
        mock_chart_ui.plotly_chart.assert_not_called()
        mock_chart_ui.button.assert_not_called()
        mock_chart_ui.caption.assert_not_called()


def test_customer_distribution_detail_keeps_counts_and_legend(mock_chart_ui):
    mock_chart_ui.button.return_value = True
    components.render_customer_distribution({
        "total_customers": 10,
        "single_purchase_customers": 8,
        "repeat_customers": 2,
    })
    mock_chart_ui.dialog.assert_called_once_with("Customer Distribution", width="medium")
    calls = {
        call.kwargs["key"]: call.args[0]
        for call in mock_chart_ui.plotly_chart.call_args_list
    }
    preview = calls["overview_customer_distribution_chart"]
    detail = calls["overview_customer_distribution_chart_detail"]
    assert list(preview.data[0].values) == list(detail.data[0].values)
    assert list(preview.data[0].labels) == list(detail.data[0].labels)
    assert detail.layout.height == 390
    assert preview.layout.height == 235
    assert mock_chart_ui.caption.call_count == 2


@pytest.mark.parametrize("total,expected", [
    (150, ("4.26", "32.60", "458.56", "21.35%", "95.00%")),
    (0, ("—", "—", "—", "—", "95.00%")),
    (None, ("—", "—", "—", "—", "95.00%")),
])
def test_customer_performance_table_uses_api_values_without_inventing_averages(
    mock_chart_ui, total, expected,
):
    components.render_customer_performance({
        "total_customers": total,
        "average_orders_per_customer": 4.26,
        "average_units_per_customer": 32.6,
        "average_revenue_per_customer": 458.56,
        "top_customer_revenue_share": 21.35,
        "customer_data_coverage": 95,
        "total_orders": 99999,
    })
    mock_chart_ui.subheader.assert_called_once_with("Customer Performance")
    html = mock_chart_ui.html.call_args.args[0]
    assert 'class="insight-customer-performance"' in html
    assert html.count('<th scope="row">') == 5
    for value in expected:
        assert f"<td>{value}</td>" in html
    assert "99999" not in html
    mock_chart_ui.caption.assert_called_once()


def test_customer_performance_preserves_real_zero_coverage(mock_chart_ui):
    components.render_customer_performance({"total_customers": 0, "customer_data_coverage": 0})
    html = mock_chart_ui.html.call_args.args[0]
    assert html.count("<td>—</td>") == 4
    assert "<td>0.00%</td>" in html


@pytest.mark.parametrize("language", ["en", "tr", "de", "fr", "it"])
def test_customer_performance_localizes_labels_and_missing_values(mock_chart_ui, language):
    from frontend.i18n import translate

    components.render_customer_performance({"total_customers": 2}, language=language)
    header = translate("overview.customer_performance", language)
    assert header != "overview.customer_performance"
    mock_chart_ui.subheader.assert_called_once_with(header)
    html = mock_chart_ui.html.call_args.args[0]
    assert html.count("<td>—</td>") == 5
    assert translate("overview.customer_coverage", language) in html
