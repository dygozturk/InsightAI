from pathlib import Path
from unittest.mock import Mock

import pytest
from streamlit.testing.v1 import AppTest

from frontend import app as app_module
from frontend import api_client as api_module
from frontend.api_client import APIClientError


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
        for button in at.sidebar.button
        if button.label == label
    )

    button.click().run()

    assert not at.exception


def test_initial_dashboard(dashboard):
    at, client = dashboard

    assert at.session_state["api_status"] is None
    assert at.session_state["analysis_report"] is None
    assert at.session_state["analysis_selection"] is None
    assert at.selectbox[0].value == "pandas"

    assert "Sales Overview" in [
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
            "Connection failed.",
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
    ]

    client.analyze_dataset.assert_called_once_with(
        "sales.csv",
        FILE_CONTENT,
        engine="pandas",
    )

    click_button(at, "Check API status")

    assert len(at.metric) == 4
    assert at.session_state["analysis_report"] is not None

    client.analyze_dataset.assert_called_once()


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
        at.selectbox[0].select_index(1).run()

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
        "Invalid dataset.",
        422,
    )

    click_button(at, "Run analysis")

    assert at.session_state["analysis_error"] == (
        "Invalid dataset."
    )

    assert at.session_state["analysis_report"] is None

    assert "Invalid dataset." in [
        error.value for error in at.error
    ]

    at.run()

    assert not at.exception
    assert at.session_state["analysis_error"] == (
        "Invalid dataset."
    )

    client.analyze_dataset.side_effect = None

    click_button(at, "Run analysis")

    assert at.session_state["analysis_error"] is None
    assert at.session_state["analysis_report"] is not None
    assert len(at.metric) == 4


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
