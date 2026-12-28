from unittest.mock import MagicMock, call

import pandas as pd
import pytest

from backend.query_plan import QueryPlan
from frontend import query_builder


@pytest.fixture
def ui(monkeypatch):
    mock_ui = MagicMock()
    mock_ui.session_state = {}

    monkeypatch.setattr(
        query_builder,
        "st",
        mock_ui,
    )

    return mock_ui


@pytest.mark.parametrize(
    "metric, group_by, country, stock_code, sort_direction, limit, expected_group, expected_filters",
    [
        (
            "total_revenue",
            "none",
            " ",
            "",
            "desc",
            100,
            None,
            {},
        ),
        (
            "total_orders",
            "country",
            " France ",
            "",
            "asc",
            1,
            "country",
            {"country": "France"},
        ),
        (
            "row_count",
            "stock_code",
            "",
            " 00123 ",
            "desc",
            1000,
            "stock_code",
            {"stock_code": "00123"},
        ),
        (
            "total_units_sold",
            "stock_code",
            "Turkey",
            "85050",
            "desc",
            100,
            "stock_code",
            {
                "country": "Turkey",
                "stock_code": "85050",
            },
        ),
    ],
)
def test_build_query_plan(
    metric,
    group_by,
    country,
    stock_code,
    sort_direction,
    limit,
    expected_group,
    expected_filters,
):
    plan = query_builder.build_query_plan(
        metric=metric,
        group_by=group_by,
        country=country,
        stock_code=stock_code,
        sort_direction=sort_direction,
        limit=limit,
    )

    assert plan == {
        "metric": metric,
        "group_by": expected_group,
        "filters": expected_filters,
        "sort_direction": sort_direction,
        "limit": limit,
    }

    # Verify compatibility with the backend contract.
    validated = QueryPlan.model_validate(plan)

    assert validated.metric == metric
    assert validated.limit == limit


@pytest.mark.parametrize("submitted", [False, True])
def test_render_query_builder(ui, submitted):

    ui.selectbox.side_effect = [
        "total_units_sold",
        "stock_code",
        "asc",
    ]

    ui.text_input.side_effect = [
        "Turkey",
        "85050",
    ]

    ui.number_input.return_value = 10
    ui.button.return_value = submitted

    result = query_builder.render_query_builder()

    ui.container.assert_called_once_with(
        border=True,
        key="query_builder_panel",
    )

    ui.button.assert_called_once_with(
        "Run query",
        type="primary",
        key="run_query",
    )

    ui.form.assert_not_called()
    ui.form_submit_button.assert_not_called()

    assert ui.session_state["query_preferences"] == {
        "query_metric": "total_units_sold",
        "query_group_by": "stock_code",
        "query_country": "Turkey",
        "query_stock_code": "85050",
        "query_sort_direction": "asc",
        "query_limit": 10,
    }

    assert ui.selectbox.call_count == 3
    assert ui.text_input.call_count == 2

    assert ui.number_input.call_args.kwargs[
        "min_value"
    ] == 1

    assert ui.number_input.call_args.kwargs[
        "max_value"
    ] == 1000

    # Initial value comes from persistent state, not a competing default.
    assert "value" not in ui.number_input.call_args.kwargs

    if submitted:
        assert result == {
            "metric": "total_units_sold",
            "group_by": "stock_code",
            "filters": {
                "country": "Turkey",
                "stock_code": "85050",
            },
            "sort_direction": "asc",
            "limit": 10,
        }

    else:
        assert result is None


def test_restore_query_preferences_initializes_defaults(ui):
    query_builder.restore_query_preferences()

    expected = {
        "query_metric": "total_revenue",
        "query_group_by": "none",
        "query_country": "",
        "query_stock_code": "",
        "query_sort_direction": "desc",
        "query_limit": 100,
    }

    assert ui.session_state["query_preferences"] == expected

    for key, value in expected.items():
        assert ui.session_state[key] == value

    assert (
        ui.session_state["query_preferences"]
        is not query_builder.QUERY_WIDGET_DEFAULTS
    )


def test_restore_query_preferences_preserves_saved_draft(ui):
    stored = {
        "query_metric": "row_count",
        "query_group_by": "country",
        "query_country": " France ",
        "query_stock_code": "00123",
        "query_sort_direction": "asc",
        "query_limit": 37,
    }

    ui.session_state["query_preferences"] = stored.copy()

    query_builder.restore_query_preferences()

    for key, value in stored.items():
        assert ui.session_state[key] == value


def test_restore_query_preferences_respects_live_widget_values(ui):
    ui.session_state["query_preferences"] = {
        "query_country": "France",
        "query_limit": 25,
    }

    # A widget may already have an updated value on a rerun.
    ui.session_state["query_country"] = "Turkey"

    query_builder.restore_query_preferences()

    assert ui.session_state["query_country"] == "Turkey"
    assert ui.session_state["query_limit"] == 25
    assert ui.session_state["query_metric"] == "total_revenue"
    assert ui.session_state["query_group_by"] == "none"
    assert ui.session_state["query_stock_code"] == ""
    assert ui.session_state["query_sort_direction"] == "desc"


@pytest.mark.parametrize(
    "result",
    [
        {},
        {
            "columns": "country",
            "rows": [],
        },
        {
            "columns": [],
            "rows": [],
        },
        {
            "columns": [42],
            "rows": [],
        },
        {
            "columns": ["unsupported_column"],
            "rows": [],
        },
        {
            "columns": ["country", "country"],
            "rows": [],
        },
        {
            "columns": ["total_revenue"],
        },
        {
            "columns": ["total_revenue"],
            "rows": {},
        },
        {
            "columns": ["total_revenue"],
            "rows": [[14.0]],
        },
        {
            "columns": ["country", "total_revenue"],
            "rows": [{"country": "France"}],
        },
        {
            "columns": ["total_revenue"],
            "rows": [
                {
                    "total_revenue": 14.0,
                    "extra": 1,
                },
            ],
        },
    ],
)
def test_build_query_result_frame_invalid(result):

    assert (
        query_builder.build_query_result_frame(result)
        is None
    )


@pytest.mark.parametrize(
    "columns, rows",
    [
        (
            ["country", "total_revenue"],
            [
                {
                    "total_revenue": 54.0,
                    "country": "France",
                },
                {
                    "country": "Turkey",
                    "total_revenue": 42.0,
                },
            ],
        ),
        (
            ["total_orders"],
            [
                {"total_orders": 4},
            ],
        ),
        (
            ["country", "row_count"],
            [],
        ),
    ],
)
def test_build_query_result_frame_valid(columns, rows):

    frame = query_builder.build_query_result_frame(
        {
            "columns": columns,
            "rows": rows,
        }
    )

    assert isinstance(frame, pd.DataFrame)
    assert list(frame.columns) == columns
    assert len(frame) == len(rows)

    assert frame.to_dict(
        orient="records"
    ) == rows


def test_render_query_results_invalid(ui):

    query_builder.render_query_results({})

    ui.subheader.assert_called_once_with(
        "Query Results"
    )

    ui.error.assert_called_once_with(
        "Invalid query result format."
    )

    ui.dataframe.assert_not_called()
    ui.expander.assert_not_called()


def test_render_query_results_empty(ui):

    plan = {
        "metric": "total_revenue",
        "group_by": "country",
    }

    metadata = {
        "result_rows": 0,
    }

    query_builder.render_query_results(
        {
            "columns": [
                "country",
                "total_revenue",
            ],
            "rows": [],
            "query_plan": plan,
            "metadata": metadata,
        }
    )

    ui.caption.assert_called_once_with(
        "Returned rows: 0"
    )

    ui.info.assert_called_once_with(
        "No rows match the executed query."
    )

    ui.dataframe.assert_not_called()
    ui.error.assert_not_called()

    assert ui.json.call_args_list == [
        call(plan),
        call(metadata),
    ]


def test_render_query_results_success(ui):

    query_builder.render_query_results(
        {
            "columns": [
                "country",
                "total_revenue",
            ],
            "rows": [
                {
                    "country": "France",
                    "total_revenue": 54.0,
                },
                {
                    "country": "Turkey",
                    "total_revenue": 42.0,
                },
            ],
        }
    )

    ui.caption.assert_called_once_with(
        "Returned rows: 2"
    )

    ui.dataframe.assert_called_once()

    displayed_styler = ui.dataframe.call_args.args[0]

    displayed_frame = displayed_styler.data

    expected = pd.DataFrame(
        {
            "Country": ["France", "Turkey"],
            "Total Revenue": [54.0, 42.0],
        }
    )

    pd.testing.assert_frame_equal(
        displayed_frame,
        expected,
    )

    rendered_html = displayed_styler.to_html()

    assert "54.00" in rendered_html
    assert "42.00" in rendered_html

    assert ui.dataframe.call_args.kwargs == {
        "width": "stretch",
        "hide_index": True,
    }

    assert ui.expander.call_args_list == [
        call("Executed Query Plan"),
        call("Query Metadata"),
    ]

    assert ui.json.call_args_list == [
        call({}),
        call({}),
    ]

    ui.error.assert_not_called()
    ui.info.assert_not_called()
