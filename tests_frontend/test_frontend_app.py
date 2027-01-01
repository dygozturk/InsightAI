import json

from copy import deepcopy
from pathlib import Path
from unittest.mock import Mock

import pytest
from streamlit.testing.v1 import AppTest

from frontend import app as app_module
from frontend import api_client as api_module
from frontend.api_client import APIClientError
from frontend.i18n import translate
from frontend.navigation import ALL_PAGES, NAVIGATION_SECTIONS
from frontend.theme import DARK_THEME, LIGHT_THEME


APP_PATH = Path(app_module.__file__)

FILE_CONTENT = b"Country,Quantity,Price\nTurkey,2,6"


@pytest.fixture
def dashboard(monkeypatch):
    client = Mock()

    client.get_health.return_value = {
        "status": "healthy",
        "service": "InsightAI API",
    }

    client.analyze_dataset.return_value = {
        "metadata": {
            "source": "sales.csv",
            "sample_size": 2,
        },
        "sales_metrics": {
            "total_revenue": 26.0,
            "total_orders": 2,
            "total_units_sold": 4,
            "average_order_value": 13.0,
            "total_customers": 2,
            "repeat_customer_rate": 0.0,
            "average_items_per_order": 2.0,
            "average_revenue_per_customer": 13.0,
        },
    }

    monkeypatch.setattr(
        api_module,
        "InsightAPIClient",
        Mock(return_value=client),
    )

    at = AppTest.from_file(
        APP_PATH,
        default_timeout=15,
    ).run()

    assert not at.exception

    return at, client


def upload_dataset(
    at,
    filename="sales.csv",
    content=FILE_CONTENT,
):
    at.file_uploader[0].set_value(
        (filename, content, "text/csv")
    ).run()

    assert not at.exception


def click_button(at, label):
    button = next(
        button
        for button in at.button
        if button.label == label
    )

    button.click().run()

    assert not at.exception


def navigate_page(at, page_id):
    """Navigate through the real sidebar rather than modifying state."""

    at.sidebar.button(key=f"nav_{page_id}").click().run()

    assert not at.exception
    assert at.session_state["active_page"] == page_id


def select_theme(at, mode):
    """Switch appearance through the real header control."""

    at.button(key=f"theme_{mode}").click().run()

    assert not at.exception
    assert at.session_state["theme_mode"] == mode
    assert at.button(key=f"theme_{mode}").proto.type == "primary"


def test_initial_dashboard(dashboard):
    at, client = dashboard

    assert at.session_state["api_status"] is None
    assert at.session_state["analysis_report"] is None
    assert at.session_state["analysis_selection"] is None
    assert at.sidebar.selectbox(key="analytics_engine").value == "pandas"
    assert at.radio(key="language").value == "en"
    assert list(at.radio(key="language").proto.options) == ["EN", "TR", "DE", "IT", "FR"]

    assert "Overview" in [
        title.value for title in at.title
    ]

    assert "Upload a CSV or XLSX" in at.info[0].value

    client.get_health.assert_not_called()
    client.analyze_dataset.assert_not_called()


@pytest.mark.parametrize(
    "health_status,message_type,expected_message",
    [
        (
            "healthy",
            "success",
            "Last check: API connected",
        ),
        (
            "unexpected",
            "warning",
            "Unexpected API status.",
        ),
        (
            None,
            "error",
            "Unable to connect to the InsightAI API.",
        ),
    ],
)
def test_api_health_status(
    dashboard,
    health_status,
    message_type,
    expected_message,
):
    at, client = dashboard

    if health_status is None:
        client.get_health.side_effect = APIClientError(
            "connection_error",
            "Connection failed.",
        )

    else:
        client.get_health.return_value = {
            "status": health_status,
        }

    click_button(at, "Check API status")

    messages = getattr(at, message_type)

    assert expected_message in [
        message.value for message in messages
    ]

    at.run()

    assert not at.exception

    assert expected_message in [
        message.value
        for message in getattr(at, message_type)
    ]

    client.get_health.assert_called_once()


def test_upload_without_analysis(dashboard):
    at, client = dashboard

    upload_dataset(at)

    assert at.session_state["analysis_report"] is None
    assert at.session_state["analysis_selection"] is not None

    assert at.info[0].value == (
        "Select Run analysis to begin."
    )

    client.analyze_dataset.assert_not_called()


def test_dataset_popover_keeps_selected_file_visible(dashboard):
    at, client = dashboard

    def sidebar_texts():
        return {
            item.proto.body
            for item in (
                *at.sidebar.get("markdown"),
                *at.sidebar.get("caption"),
            )
        }

    assert "sales.csv" not in sidebar_texts()
    assert at.sidebar.button(key="run_analysis").proto.disabled

    upload_dataset(at)
    assert "sales.csv" in sidebar_texts()
    assert not at.sidebar.button(key="run_analysis").proto.disabled

    at.sidebar.file_uploader[0].clear().run()
    assert not at.exception
    assert "sales.csv" not in sidebar_texts()
    assert at.sidebar.button(key="run_analysis").proto.disabled
    client.analyze_dataset.assert_not_called()


def test_analysis_success_and_persistence(dashboard):
    at, client = dashboard

    upload_dataset(at)

    click_button(at, "Run analysis")

    assert at.session_state["analysis_report"] == (
        client.analyze_dataset.return_value
    )

    assert [metric.value for metric in at.metric] == [
        "26.00",
        "2",
        "4",
        "13.00",
        "2",
        "0.00%",
        "2.00",
        "13.00",
    ]

    client.analyze_dataset.assert_called_once_with(
        "sales.csv",
        FILE_CONTENT,
        engine="pandas",
    )

    click_button(at, "Check API status")

    assert len(at.metric) == 8
    assert at.session_state["analysis_report"] is not None

    client.analyze_dataset.assert_called_once()


def test_compact_header_status_tracks_current_analysis(dashboard):
    at, client = dashboard

    def status_text(language, engine):
        return (
            translate("analysis.completed", language)
            + " · "
            + translate("analysis.engine", language, engine=engine)
        )

    def caption_texts():
        return {
            element.proto.body
            for element in (*at.get("markdown"), *at.get("caption"))
        }

    initial_status = status_text("en", "Pandas")

    assert initial_status not in caption_texts()
    upload_dataset(at)
    click_button(at, "Run analysis")

    assert initial_status in caption_texts()

    at.radio(key="language").set_value("tr").run()
    assert not at.exception
    assert initial_status not in caption_texts()
    translated_status = status_text("tr", "Pandas")
    assert translated_status in caption_texts()
    client.analyze_dataset.assert_called_once()

    at.sidebar.selectbox(key="analytics_engine").select_index(1).run()
    assert not at.exception
    assert translated_status not in caption_texts()
    assert at.session_state["analysis_report"] is None


@pytest.mark.parametrize(
    "change",
    ["engine", "content", "filename", "remove"],
)
def test_selection_change_clears_report(
    dashboard,
    change,
):
    at, client = dashboard

    upload_dataset(at)
    click_button(at, "Run analysis")

    assert at.session_state["analysis_report"] is not None

    if change == "engine":
        at.sidebar.selectbox(key="analytics_engine").select_index(1).run()

    elif change == "content":
        upload_dataset(
            at,
            content=b"Country,Quantity,Price\nFrance,3,7",
        )

    elif change == "filename":
        upload_dataset(
            at,
            filename="another_sales.csv",
        )

    else:
        at.file_uploader[0].clear().run()

    assert not at.exception
    assert at.session_state["analysis_report"] is None
    assert at.session_state["analysis_error"] is None
    assert len(at.metric) == 0

    client.analyze_dataset.assert_called_once()


def test_analysis_error_and_retry(dashboard):
    at, client = dashboard

    upload_dataset(at)

    client.analyze_dataset.side_effect = APIClientError(
        "unprocessable_entity",
        "Invalid or unreadable dataset.",
        422,
    )

    click_button(at, "Run analysis")

    assert at.session_state["analysis_error"] == (
        "unprocessable_entity",
        "Invalid or unreadable dataset.",
    )

    assert at.session_state["analysis_report"] is None

    assert "Invalid or unreadable dataset." in [
        error.value for error in at.error
    ]

    at.run()

    assert not at.exception
    assert at.session_state["analysis_error"] == (
        "unprocessable_entity",
        "Invalid or unreadable dataset.",
    )

    client.analyze_dataset.side_effect = None

    click_button(at, "Run analysis")

    assert at.session_state["analysis_error"] is None
    assert at.session_state["analysis_report"] is not None
    assert len(at.metric) == 8


@pytest.mark.parametrize(
    "sales_metrics",
    [None, []],
)
def test_unavailable_sales_metrics(
    dashboard,
    sales_metrics,
):
    at, client = dashboard

    client.analyze_dataset.return_value = {
        "metadata": {},
        "sales_metrics": sales_metrics,
    }

    upload_dataset(at)
    click_button(at, "Run analysis")

    assert "Sales metrics are unavailable." in [
        warning.value for warning in at.warning
    ]

    assert len(at.metric) == 0

def assert_chart_theme(at, theme, count):
    """Check the rendered Plotly layouts, not only widget state."""

    charts = at.get("plotly_chart")

    assert len(charts) == count

    for chart in charts:
        layout = json.loads(chart.proto.spec)["layout"]

        assert layout["paper_bgcolor"] == theme.surface
        assert layout["plot_bgcolor"] == theme.surface
        assert layout["font"]["color"] == theme.text
        assert layout["colorway"] == list(theme.chart_colors)


def test_analysis_renders_all_charts(dashboard):
    at, client = dashboard

    sales_metrics = (
        client.analyze_dataset.return_value[
            "sales_metrics"
        ]
    )

    sales_metrics.update({
        "monthly_revenue": [
            {"Month": "2009-12", "Revenue": 26.0},
        ],
        "daily_revenue": [
            {"Date": "2009-12-01", "Revenue": 26.0},
        ],
        "monthly_orders": [
            {"Month": "2009-12", "Orders": 2},
        ],
        "monthly_units_sold": [
            {"Month": "2009-12", "Units": 4},
        ],
        "monthly_aov": [
            {"Month": "2009-12", "AOV": 13.0},
        ],
        "monthly_revenue_growth": [
            {
                "Month": "2009-12",
                "GrowthRate": None,
                "GrowthStatus": "no_previous_month",
                "IsComparable": False,
            },
            {
                "Month": "2010-01",
                "GrowthRate": 25.0,
                "GrowthStatus": "comparable",
                "IsComparable": True,
            },
        ],
        "top_revenue_products": [
            {
                "StockCode": "85049",
                "Description": "Notebook",
                "Revenue": 14.0,
            },
        ],
        "top_selling_products": [
            {
                "StockCode": "85048",
                "Description": "Pen",
                "Quantity": 2,
            },
        ],
        "top_revenue_customers": [
            {
                "Customer ID": "102",
                "Revenue": 14.0,
            },
        ],
        "single_purchase_customers": 2,
        "repeat_customers": 0,
        "average_orders_per_customer": 1.0,
        "average_units_per_customer": 2.0,
        "top_customer_revenue_share": 53.85,
        "customer_data_coverage": 100.0,
    })

    upload_dataset(at)
    click_button(at, "Run analysis")

    pages = {
        "overview": (
            "Overview",
            8,
            {
                "Monthly Revenue Trend",
                "Monthly Orders",
                "Units Sold",
                "Average Order Value",
                "Revenue Growth",
                "Top Revenue Products",
                "Top Selling Products",
                "Customer Distribution",
            },
        ),
        "sales": (
            "Sales Analysis",
            4,
            {"Monthly Revenue", "Daily Revenue", "Monthly Orders"},
        ),
        "products": (
            "Product Analysis",
            0,
            {"Top Revenue Products", "Top Selling Products"},
        ),
        "customers": (
            "Customer Analysis",
            0,
            {"Top Revenue Customers"},
        ),
    }

    all_chart_titles = set().union(
        *(titles for _, _, titles in pages.values())
    )

    # Charts survive unrelated actions while staying on the same page.
    click_button(at, "Check API status")
    assert_chart_theme(at, LIGHT_THEME, 8)

    for mode, theme in (
        ("light", LIGHT_THEME),
        ("dark", DARK_THEME),
    ):
        select_theme(at, mode)

        assert not at.exception
        assert at.session_state["theme_mode"] == mode

        for page_id, (title, metric_count, expected) in pages.items():
            navigate_page(at, page_id)

            assert title in [item.value for item in at.title]
            assert len(at.metric) == metric_count
            assert_chart_theme(at, theme, len(expected))
            if page_id == "overview":
                assert "Customer Performance" in [item.value for item in at.subheader]
                specs = [
                    json.loads(chart.proto.spec)
                    for chart in at.get("plotly_chart")
                ]
                assert sorted(spec["layout"]["height"] for spec in specs) == [
                    100, 100, 100, 100, 180, 180, 235, 280,
                ]
                assert any(
                    spec["data"][0].get("fill") == "tozeroy"
                    for spec in specs
                )
            assert {
                item.value for item in at.subheader
                if item.value in all_chart_titles
            } == expected

            # No analysis or query execution on navigation.
            client.analyze_dataset.assert_called_once()
            client.query_dataset.assert_not_called()

    navigate_page(at, "overview")
    select_theme(at, "light")

    assert not at.exception
    assert len(at.metric) == 8
    assert_chart_theme(at, LIGHT_THEME, 8)

    client.analyze_dataset.assert_called_once()

    # A new engine selection must clear old results.
    at.sidebar.selectbox(key="analytics_engine").select_index(1).run()

    assert not at.exception
    assert len(at.metric) == 0
    assert len(at.get("plotly_chart")) == 0

    assert at.session_state["analysis_report"] is None

def test_overview_chart_detail_does_not_run_analysis_again(dashboard):
    at, client = dashboard
    client.analyze_dataset.return_value["sales_metrics"]["monthly_aov"] = [
        {"Month": "2025-01", "AOV": 12.5},
        {"Month": "2025-02", "AOV": 15.0},
    ]
    upload_dataset(at)
    click_button(at, "Run analysis")

    at.button(key="expand_monthly_aov_chart").click().run()

    assert not at.exception
    assert at.session_state["active_page"] == "overview"
    assert len(at.metric) == 8
    client.analyze_dataset.assert_called_once()
    client.query_dataset.assert_not_called()


def test_overview_product_preview_keeps_full_ranking_on_products_page(dashboard):
    at, client = dashboard
    metrics = client.analyze_dataset.return_value["sales_metrics"]
    metrics["top_revenue_products"] = [
        {
            "StockCode": f"{index:03}",
            "Description": f"Product {index}",
            "Revenue": 100 - index,
        }
        for index in range(8)
    ]

    def ranking_spec():
        return next(
            spec
            for chart in at.get("plotly_chart")
            if (spec := json.loads(chart.proto.spec))["data"][0].get("orientation") == "h"
        )

    upload_dataset(at)
    click_button(at, "Run analysis")

    preview = ranking_spec()
    assert preview["layout"]["height"] == 180
    assert preview["data"][0]["y"] == [f"{index:03}" for index in range(5)]

    navigate_page(at, "products")
    full = ranking_spec()
    assert full["data"][0]["y"] == [f"{index:03}" for index in range(8)]
    assert len(at.session_state["analysis_report"]["sales_metrics"]["top_revenue_products"]) == 8
    client.analyze_dataset.assert_called_once()


def test_analysis_renders_data_quality(dashboard):
    at, client = dashboard

    client.analyze_dataset.return_value.update(
        {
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
    )

    upload_dataset(at)
    navigate_page(at, "quality")

    assert "Run analysis to view data quality metrics." in [
        item.value for item in at.info
    ]

    click_button(at, "Run analysis")

    assert not at.exception
    assert "Data Quality" in [item.value for item in at.title]
    assert not at.tabs

    metrics = {
        metric.label: metric.value
        for metric in at.metric
    }

    assert len(metrics) == 12

    assert metrics["Total Rows"] == "6"
    assert metrics["Analyzed Columns"] == "10"
    assert metrics["Missing Values"] == "1"
    assert metrics["Duplicate Rows"] == "1"
    assert metrics["Invalid Quantity"] == "1"
    assert metrics["Invalid Price"] == "1"

    assert metrics["Raw Rows"] == "6"
    assert metrics["Cleaned Rows"] == "3"
    assert metrics["Removed Rows"] == "3"
    assert metrics["Retention Rate"] == "50.00%"

    assert metrics["Remaining Duplicates"] == "0"
    assert metrics["Missing Customers"] == "1"

    assert_chart_theme(at, LIGHT_THEME, 1)

    # Unrelated interactions must preserve results.
    click_button(at, "Check API status")

    assert not at.exception
    assert len(at.metric) == 12
    assert_chart_theme(at, LIGHT_THEME, 1)

    for mode, theme in (
        ("dark", DARK_THEME),
        ("light", LIGHT_THEME),
    ):
        select_theme(at, mode)

        assert not at.exception
        assert at.session_state["theme_mode"] == mode
        assert len(at.metric) == 12
        assert_chart_theme(at, theme, 1)

    client.analyze_dataset.assert_called_once()

    # Switching engines must clear previous results.
    at.sidebar.selectbox(key="analytics_engine").select_index(1).run()

    assert not at.exception
    assert len(at.metric) == 0
    assert len(at.get("plotly_chart")) == 0

def make_query_response():
    """Create a valid analytical query response."""

    return {
        "metadata": {
            "source": "sales.csv",
            "raw_rows": 4,
            "cleaned_rows": 4,
            "result_rows": 1,
        },
        "query_plan": {
            "metric": "total_units_sold",
            "group_by": "stock_code",
            "filters": {
                "country": "Turkey",
                "stock_code": "85050",
            },
            "sort_direction": "desc",
            "limit": 100,
        },
        "columns": [
            "stock_code",
            "total_units_sold",
        ],
        "rows": [
            {
                "stock_code": "85050",
                "total_units_sold": 3,
            },
        ],
    }


def submit_dashboard_query(at):
    """Submit a structured query through the dashboard."""

    if at.session_state["active_page"] != "query":
        navigate_page(at, "query")

    at.selectbox(
        key="query_metric"
    ).select_index(2)

    at.selectbox(
        key="query_group_by"
    ).select_index(2)

    at.text_input(
        key="query_country"
    ).set_value(" Turkey ")

    at.text_input(
        key="query_stock_code"
    ).set_value("85050")

    at.selectbox(
        key="query_sort_direction"
    ).select_index(0)

    at.number_input(
        key="query_limit"
    ).set_value(100)

    next(
        button
        for button in at.button
        if button.label == "Run query"
    ).click().run()


def test_query_executes_without_sales_analysis(dashboard):
    at, client = dashboard

    response = make_query_response()

    client.query_dataset.return_value = response

    upload_dataset(at)

    client.query_dataset.assert_not_called()
    client.analyze_dataset.assert_not_called()

    submit_dashboard_query(at)

    assert not at.exception

    client.query_dataset.assert_called_once_with(
        "sales.csv",
        FILE_CONTENT,
        response["query_plan"],
    )

    client.analyze_dataset.assert_not_called()

    assert at.session_state["query_result"] == response
    assert at.session_state["query_error"] is None

    frame = at.dataframe[0].value

    assert list(frame.columns) == [
        "Stock Code",
        "Units Sold",
    ]

    assert frame.to_dict("records") == [
        {
            "Stock Code": "85050",
            "Units Sold": 3,
        }
    ]


def test_query_survives_unrelated_dashboard_actions(
    dashboard,
):
    at, client = dashboard

    response = make_query_response()

    client.query_dataset.return_value = response

    upload_dataset(at)

    submit_dashboard_query(at)

    click_button(at, "Check API status")

    assert at.session_state["query_result"] == response

    click_button(at, "Run analysis")

    assert at.session_state["analysis_report"] is not None
    assert at.session_state["query_result"] == response

    at.sidebar.selectbox(key="analytics_engine").select_index(1).run()

    assert not at.exception

    assert at.session_state["analysis_report"] is None
    assert at.session_state["query_result"] == response
    assert at.session_state["query_error"] is None

    client.query_dataset.assert_called_once()


def test_query_error_and_successful_retry(dashboard):
    from frontend.api_client import APIClientError

    at, client = dashboard

    response = make_query_response()

    client.query_dataset.side_effect = [
        response,
        APIClientError(
            "connection_error",
            "Query failed.",
        ),
        response,
    ]

    upload_dataset(at)

    submit_dashboard_query(at)

    assert at.session_state["query_result"] == response

    submit_dashboard_query(at)

    assert not at.exception
    assert at.session_state["query_result"] is None
    assert at.session_state["query_error"] == (
        "connection_error",
        "Query failed.",
    )

    assert any(
        error.value == "Unable to connect to the InsightAI API."
        for error in at.error
    )

    submit_dashboard_query(at)

    assert not at.exception
    assert at.session_state["query_result"] == response
    assert at.session_state["query_error"] is None

    assert client.query_dataset.call_count == 3


def test_dashboard_query_empty_result(dashboard):
    at, client = dashboard

    response = make_query_response()

    response["rows"] = []
    response["metadata"]["result_rows"] = 0

    client.query_dataset.return_value = response

    upload_dataset(at)

    submit_dashboard_query(at)

    assert not at.exception
    assert at.session_state["query_result"] == response
    assert at.session_state["query_error"] is None

    assert any(
        info.value == "No rows match the executed query."
        for info in at.info
    )

    assert len(at.dataframe) == 0


@pytest.mark.parametrize(
    "change",
    [
        "filename",
        "content",
        "remove",
    ],
)
def test_query_resets_when_dataset_changes(
    dashboard,
    change,
):
    at, client = dashboard

    response = make_query_response()

    client.query_dataset.return_value = response

    upload_dataset(at)

    submit_dashboard_query(at)

    assert at.session_state["query_result"] == response

    if change == "filename":
        upload_dataset(
            at,
            filename="another_sales.csv",
        )

    elif change == "content":
        upload_dataset(
            at,
            content=FILE_CONTENT + b"\n",
        )

    else:
        at.file_uploader[0].set_value(None).run()

    assert not at.exception

    assert at.session_state["query_result"] is None
    assert at.session_state["query_error"] is None

    assert len(at.dataframe) == 0

    client.query_dataset.assert_called_once()

@pytest.mark.parametrize(
    "operation, code, detail, english_message, turkish_message",
    [
        (
            "health",
            "connection_error",
            "Connection failed.",
            "Unable to connect to the InsightAI API.",
            "InsightAI API'sine bağlanılamadı.",
        ),
        (
            "analysis",
            "unprocessable_entity",
            "Invalid or unreadable dataset.",
            "Invalid or unreadable dataset.",
            "Geçersiz veya okunamayan veri seti.",
        ),
        (
            "query",
            "connection_error",
            "Query failed.",
            "Unable to connect to the InsightAI API.",
            "InsightAI API'sine bağlanılamadı.",
        ),
    ],
)
def test_error_retranslation_on_language_change(
    dashboard,
    operation,
    code,
    detail,
    english_message,
    turkish_message,
):
    at, client = dashboard

    api_error = APIClientError(code, detail)

    if operation == "health":
        api_method = client.get_health
        api_method.side_effect = api_error

        click_button(at, "Check API status")

        state_key = "api_status"
        expected_state = ("error", (code, detail))

    elif operation == "analysis":
        api_method = client.analyze_dataset
        api_method.side_effect = api_error

        upload_dataset(at)
        click_button(at, "Run analysis")

        state_key = "analysis_error"
        expected_state = (code, detail)

    else:
        api_method = client.query_dataset
        api_method.side_effect = api_error

        upload_dataset(at)
        submit_dashboard_query(at)

        state_key = "query_error"
        expected_state = (code, detail)

    assert not at.exception
    assert at.session_state[state_key] == expected_state

    assert english_message in [
        error.value for error in at.error
    ]

    at.radio(key="language").set_value("tr").run()

    assert not at.exception
    assert at.session_state["language"] == "tr"
    assert at.session_state[state_key] == expected_state

    assert turkish_message in [
        error.value for error in at.error
    ]

    assert english_message not in [
        error.value for error in at.error
    ]

    at.radio(key="language").set_value("en").run()

    assert not at.exception
    assert at.session_state["language"] == "en"
    assert at.session_state[state_key] == expected_state

    assert english_message in [
        error.value for error in at.error
    ]

    api_method.assert_called_once()


def test_language_change_preserves_analysis_and_query(
    dashboard,
):
    at, client = dashboard

    response = make_query_response()
    client.query_dataset.return_value = response

    upload_dataset(at)

    click_button(at, "Run analysis")
    submit_dashboard_query(at)

    report = at.session_state["analysis_report"]
    query_result = at.session_state["query_result"]

    analysis_selection = at.session_state[
        "analysis_selection"
    ]

    query_selection = at.session_state[
        "query_selection"
    ]

    assert report is not None
    assert query_result == response

    for language in ("tr", "de", "fr", "it", "en"):
        at.radio(key="language").set_value(language).run()

        assert not at.exception
        assert at.session_state["language"] == language

        assert at.session_state["analysis_report"] == report
        assert at.session_state["query_result"] == query_result

        assert (
            at.session_state["analysis_selection"]
            == analysis_selection
        )

        assert (
            at.session_state["query_selection"]
            == query_selection
        )

        assert at.session_state["analysis_error"] is None
        assert at.session_state["query_error"] is None

    client.analyze_dataset.assert_called_once()
    client.query_dataset.assert_called_once()


def test_theme_default_and_localized_options(dashboard):
    at, client = dashboard

    assert at.session_state["theme_mode"] == "light"
    assert at.button(key="theme_light").proto.type == "primary"
    assert at.button(key="theme_dark").proto.type == "secondary"

    select_theme(at, "dark")

    localized_options = [
        ("tr", "Gündüz modu", "Gece modu"),
        ("de", "Heller Modus", "Dunkler Modus"),
        ("fr", "Mode clair", "Mode sombre"),
        ("it", "Modalità chiara", "Modalità scura"),
        ("en", "Light mode", "Dark mode"),
    ]

    for language, light_label, dark_label in localized_options:
        at.radio(key="language").set_value(language).run()

        assert not at.exception
        assert at.session_state["language"] == language
        assert at.session_state["theme_mode"] == "dark"

        light_button = at.button(key="theme_light")
        dark_button = at.button(key="theme_dark")

        assert light_button.label == light_label
        assert light_button.proto.help == light_label
        assert light_button.proto.type == "secondary"
        assert dark_button.label == dark_label
        assert dark_button.proto.help == dark_label
        assert dark_button.proto.type == "primary"

    select_theme(at, "light")
    assert at.button(key="theme_dark").proto.type == "secondary"

    client.get_health.assert_not_called()
    client.analyze_dataset.assert_not_called()
    client.query_dataset.assert_not_called()


def test_theme_change_preserves_analysis_query_and_api_status(
    dashboard,
):
    at, client = dashboard

    response = make_query_response()
    client.query_dataset.return_value = response

    upload_dataset(at)
    click_button(at, "Check API status")
    click_button(at, "Run analysis")
    submit_dashboard_query(at)

    assert not at.exception
    assert at.session_state["api_status"] == (
        "healthy",
        "status.api_connected",
    )
    assert at.session_state["analysis_report"] == (
        client.analyze_dataset.return_value
    )
    assert at.session_state["query_result"] == response
    assert at.session_state["analysis_error"] is None
    assert at.session_state["query_error"] is None

    keys = (
        "language",
        "analytics_engine",
        "api_status",
        "analysis_selection",
        "analysis_report",
        "analysis_error",
        "query_selection",
        "query_result",
        "query_error",
    )

    expected_state = {
        key: deepcopy(at.session_state[key])
        for key in keys
    }

    expected_rows = at.dataframe[0].value.to_dict("records")

    navigate_page(at, "overview")

    expected_metrics = [
        (metric.label, metric.value)
        for metric in at.metric
    ]

    assert len(expected_metrics) == 8
    assert expected_rows == [
        {"Stock Code": "85050", "Units Sold": 3},
    ]

    for mode in ("dark", "light"):
        select_theme(at, mode)

        assert not at.exception
        assert at.session_state["theme_mode"] == mode

        for key, value in expected_state.items():
            assert at.session_state[key] == value

        assert [
            (metric.label, metric.value)
            for metric in at.metric
        ] == expected_metrics

        assert not at.dataframe

        navigate_page(at, "query")

        assert (
            at.dataframe[0].value.to_dict("records")
            == expected_rows
        )
        assert len(at.metric) == 0

        for key, value in expected_state.items():
            assert at.session_state[key] == value

        navigate_page(at, "overview")

    client.get_health.assert_called_once()
    client.analyze_dataset.assert_called_once()
    client.query_dataset.assert_called_once()


def test_theme_change_preserves_api_errors(dashboard):
    at, client = dashboard

    client.get_health.side_effect = APIClientError(
        "connection_error",
        "Connection failed.",
    )

    client.analyze_dataset.side_effect = APIClientError(
        "unprocessable_entity",
        "Invalid or unreadable dataset.",
        422,
    )

    client.query_dataset.side_effect = APIClientError(
        "connection_error",
        "Query failed.",
    )

    upload_dataset(at)
    click_button(at, "Check API status")
    click_button(at, "Run analysis")
    submit_dashboard_query(at)

    expected_state = {
        "api_status": (
            "error",
            ("connection_error", "Connection failed."),
        ),
        "analysis_error": (
            "unprocessable_entity",
            "Invalid or unreadable dataset.",
        ),
        "query_error": (
            "connection_error",
            "Query failed.",
        ),
    }

    for key, value in expected_state.items():
        assert at.session_state[key] == value

    query_messages = [
        "Unable to connect to the InsightAI API.",
        "Unable to connect to the InsightAI API.",
    ]
    analysis_messages = sorted([
        "Unable to connect to the InsightAI API.",
        "Invalid or unreadable dataset.",
    ])

    assert sorted(error.value for error in at.error) == query_messages

    for mode in ("dark", "light"):
        select_theme(at, mode)

        assert not at.exception
        assert at.session_state["theme_mode"] == mode

        for key, value in expected_state.items():
            assert at.session_state[key] == value

        assert at.session_state["analysis_report"] is None
        assert at.session_state["query_result"] is None

        assert sorted(
            error.value for error in at.error
        ) == query_messages

        navigate_page(at, "overview")

        assert sorted(
            error.value for error in at.error
        ) == analysis_messages

        navigate_page(at, "quality")

        assert sorted(
            error.value for error in at.error
        ) == analysis_messages

        navigate_page(at, "query")

    client.get_health.assert_called_once()
    client.analyze_dataset.assert_called_once()
    client.query_dataset.assert_called_once()


def test_theme_change_applies_dashboard_styles(
    dashboard,
    monkeypatch,
):
    import streamlit as st

    from frontend.styles import build_dashboard_styles

    at, client = dashboard

    render_html = Mock(wraps=st.html)
    monkeypatch.setattr(st, "html", render_html)

    for mode, theme in (
        ("dark", DARK_THEME),
        ("light", LIGHT_THEME),
    ):
        render_html.reset_mock()

        select_theme(at, mode)

        assert not at.exception
        assert at.session_state["theme_mode"] == mode

        render_html.assert_any_call(
            build_dashboard_styles(theme)
        )

    client.get_health.assert_not_called()
    client.analyze_dataset.assert_not_called()
    client.query_dataset.assert_not_called()



def test_sales_kpis_use_dedicated_style_container(
    dashboard,
    monkeypatch,
):
    import streamlit as st

    at, client = dashboard

    container = Mock(wraps=st.container)
    monkeypatch.setattr(st, "container", container)

    upload_dataset(at)
    click_button(at, "Run analysis")

    container.assert_any_call(key="sales_kpis")
    container.assert_any_call(key="overview_secondary_kpis")

    assert [metric.value for metric in at.metric] == [
        "26.00",
        "2",
        "4",
        "13.00",
        "2",
        "0.00%",
        "2.00",
        "13.00",
    ]

    container.reset_mock()

    select_theme(at, "dark")

    assert not at.exception
    container.assert_any_call(key="sales_kpis")
    container.assert_any_call(key="overview_secondary_kpis")
    assert [metric.value for metric in at.metric] == [
        "26.00",
        "2",
        "4",
        "13.00",
        "2",
        "0.00%",
        "2.00",
        "13.00",
    ]

    client.analyze_dataset.assert_called_once()


def test_active_page_state_is_independent_of_dashboard_preferences(
    dashboard,
):
    at, client = dashboard

    assert at.session_state["active_page"] == "overview"

    navigate_page(at, "products")

    assert "Product Analysis" in [item.value for item in at.title]

    at.radio(key="language").set_value("tr").run()
    select_theme(at, "dark")

    assert not at.exception
    assert at.session_state["active_page"] == "products"
    assert at.session_state["language"] == "tr"
    assert at.session_state["theme_mode"] == "dark"
    assert "Ürün Analizi" in [item.value for item in at.title]

    at.session_state["active_page"] = "forecast"
    at.run()

    assert not at.exception
    assert at.session_state["active_page"] == "overview"
    assert at.session_state["language"] == "tr"
    assert at.session_state["theme_mode"] == "dark"

    client.get_health.assert_not_called()
    client.analyze_dataset.assert_not_called()
    client.query_dataset.assert_not_called()


def test_navigation_menu_has_all_destinations(dashboard):
    at, client = dashboard

    assert not at.tabs

    sidebar_texts = {item.value for item in at.sidebar.markdown}

    assert translate("app.tagline", "en") in sidebar_texts
    assert {
        translate(section.label_key, "en")
        for section in NAVIGATION_SECTIONS
    }.issubset(sidebar_texts)

    for page in ALL_PAGES:
        button = at.sidebar.button(key=f"nav_{page.page_id}")
        assert button.proto.disabled is (not page.available)
        assert button.label == translate(page.label_key, "en")
        assert button.proto.help == ("" if page.available else "Coming soon")

    assert at.sidebar.button(key="nav_overview").proto.type == "primary"

    assert at.sidebar.file_uploader[0].key == "dataset_upload"
    assert at.sidebar.button(key="run_analysis").proto.disabled
    assert at.sidebar.selectbox(key="analytics_engine").value == "pandas"
    assert at.radio(key="language").value == "en"
    assert list(at.radio(key="language").proto.options) == ["EN", "TR", "DE", "IT", "FR"]
    assert at.button(key="theme_light").proto.type == "primary"
    assert at.button(key="theme_dark").proto.type == "secondary"
    assert not any(
        widget.key in {"language", "theme_mode"}
        for widget in at.sidebar.selectbox
    )
    assert not any(
        widget.key == "language"
        for widget in at.sidebar.radio
    )
    assert not any(
        button.key in {"theme_light", "theme_dark"}
        for button in at.sidebar.button
    )
    assert at.button(key="check_api_status").label == "Check API status"
    assert not any(
        button.key == "check_api_status"
        for button in at.sidebar.button
    )

    navigate_page(at, "sales")

    assert at.sidebar.button(key="nav_overview").proto.type == "secondary"
    assert at.sidebar.button(key="nav_sales").proto.type == "primary"

    for language, label in (
        ("tr", "Satış Analizi"),
        ("de", "Verkaufsanalyse"),
        ("fr", "Analyse des ventes"),
        ("it", "Analisi delle vendite"),
        ("en", "Sales Analysis"),
    ):
        at.radio(key="language").set_value(language).run()

        assert not at.exception
        assert at.session_state["active_page"] == "sales"
        assert at.sidebar.button(key="nav_sales").label == label
        assert label in [item.value for item in at.title]

    client.get_health.assert_not_called()
    client.analyze_dataset.assert_not_called()
    client.query_dataset.assert_not_called()



def test_query_draft_survives_hidden_widgets_without_execution(
    dashboard,
):
    at, client = dashboard

    response = make_query_response()
    response["query_plan"] = {
        "metric": "total_units_sold",
        "group_by": "stock_code",
        "filters": {
            "country": "France",
            "stock_code": "00123",
        },
        "sort_direction": "asc",
        "limit": 37,
    }
    response["rows"] = [
        {"stock_code": "00123", "total_units_sold": 3},
    ]
    client.query_dataset.return_value = response

    upload_dataset(at)
    navigate_page(at, "query")

    assert at.number_input(key="query_limit").value == 100

    at.selectbox(key="query_metric").select("total_units_sold").run()
    at.selectbox(key="query_group_by").select("stock_code").run()
    at.text_input(key="query_country").set_value(" France ").run()
    at.text_input(key="query_stock_code").set_value("00123").run()
    at.selectbox(key="query_sort_direction").select("asc").run()
    at.number_input(key="query_limit").set_value(37).run()

    expected = {
        "query_metric": "total_units_sold",
        "query_group_by": "stock_code",
        "query_country": " France ",
        "query_stock_code": "00123",
        "query_sort_direction": "asc",
        "query_limit": 37,
    }

    assert not at.exception
    assert at.session_state["query_preferences"] == expected
    assert at.session_state["query_result"] is None
    client.query_dataset.assert_not_called()

    at.radio(key="language").set_value("tr").run()
    select_theme(at, "dark")
    at.radio(key="language").set_value("en").run()

    assert not at.exception
    assert at.session_state["query_preferences"] == expected

    # Leaving the page hides its controls but preserves the draft.
    navigate_page(at, "overview")

    assert not any(
        widget.key == "query_metric" for widget in at.selectbox
    )
    assert at.session_state["query_preferences"] == expected
    assert at.session_state["query_result"] is None

    navigate_page(at, "query")

    assert at.text_input(key="query_stock_code").value == "00123"
    assert at.number_input(key="query_limit").value == 37
    assert at.session_state["query_preferences"] == expected
    client.query_dataset.assert_not_called()

    # Removing the dataset hides the query controls and clears results.
    # Their independent preferences must survive widget cleanup.
    at.file_uploader[0].clear().run()

    assert not at.exception
    assert not any(
        widget.key == "query_metric" for widget in at.selectbox
    )
    assert at.session_state["query_preferences"] == expected
    assert at.session_state["query_result"] is None

    upload_dataset(at)

    assert at.selectbox(key="query_metric").value == "total_units_sold"
    assert at.selectbox(key="query_group_by").value == "stock_code"
    assert at.text_input(key="query_country").value == " France "
    assert at.text_input(key="query_stock_code").value == "00123"
    assert at.selectbox(key="query_sort_direction").value == "asc"
    assert at.number_input(key="query_limit").value == 37
    assert at.session_state["query_preferences"] == expected

    client.query_dataset.assert_not_called()
    client.analyze_dataset.assert_not_called()

    at.button(key="run_query").click().run()

    assert not at.exception
    assert at.session_state["query_result"] == response
    assert at.session_state["query_preferences"] == expected

    client.query_dataset.assert_called_once_with(
        "sales.csv",
        FILE_CONTENT,
        response["query_plan"],
    )


def test_query_draft_edit_preserves_last_executed_result(
    dashboard,
):
    at, client = dashboard

    response = make_query_response()
    client.query_dataset.return_value = response

    upload_dataset(at)
    submit_dashboard_query(at)

    assert not at.exception
    assert at.session_state["query_result"] == response

    at.text_input(key="query_country").set_value("France").run()

    assert not at.exception
    assert at.session_state["query_preferences"]["query_country"] == "France"
    assert at.session_state["query_result"] == response
    assert at.session_state["query_error"] is None

    client.query_dataset.assert_called_once()
    client.analyze_dataset.assert_not_called()
