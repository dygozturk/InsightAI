"""Structured query builder for the InsightAI dashboard."""

from functools import partial

import pandas as pd
import streamlit as st

from frontend.i18n import (
    DEFAULT_LANGUAGE,
    translate,
)

from frontend.formatters import (
    MISSING_VALUE,
    format_number,
    get_number_separators,
)

METRIC_LABELS = {
    "total_revenue": "metric.total_revenue",
    "total_orders": "metric.total_orders",
    "total_units_sold": "metric.total_units_sold",
    "row_count": "metric.row_count",
}

GROUP_BY_LABELS = {
    "none": "query.no_grouping",
    "country": "field.country",
    "stock_code": "field.stock_code",
}

SORT_LABELS = {
    "desc": "query.sort_descending",
    "asc": "query.sort_ascending",
}

RESULT_COLUMN_LABELS = {
    **METRIC_LABELS,
    "country": "field.country",
    "stock_code": "field.stock_code",
}

DEFAULT_QUERY_LIMIT = 100
MAX_QUERY_LIMIT = 1000
MAX_FILTER_LENGTH = 200

QUERY_PREFERENCES_KEY = "query_preferences"

QUERY_WIDGET_DEFAULTS = {
    "query_metric": "total_revenue",
    "query_group_by": "none",
    "query_country": "",
    "query_stock_code": "",
    "query_sort_direction": "desc",
    "query_limit": DEFAULT_QUERY_LIMIT,
}


def restore_query_preferences() -> None:
    """Restore saved values before creating query input widgets."""

    preferences = st.session_state.setdefault(
        QUERY_PREFERENCES_KEY,
        QUERY_WIDGET_DEFAULTS.copy(),
    )

    for key, default in QUERY_WIDGET_DEFAULTS.items():
        st.session_state.setdefault(
            key,
            preferences.get(key, default),
        )


def _translate_labels(
    labels: dict[str, str],
    language: str,
) -> dict[str, str]:
    """Translate display labels without changing their keys."""

    return {
        key: translate(label, language)
        for key, label in labels.items()
    }


def build_query_plan(
    metric: str,
    group_by: str,
    country: str,
    stock_code: str,
    sort_direction: str,
    limit: int,
) -> dict:
    """Build a structured query plan from UI selections."""

    filters = {}

    country = country.strip()
    stock_code = stock_code.strip()

    if country:
        filters["country"] = country

    if stock_code:
        filters["stock_code"] = stock_code

    return {
        "metric": metric,
        "group_by": None if group_by == "none" else group_by,
        "filters": filters,
        "sort_direction": sort_direction,
        "limit": limit,
    }


def render_query_builder(
    language: str = DEFAULT_LANGUAGE,
) -> dict | None:
    """Render persistent query inputs and return a plan on execution."""

    restore_query_preferences()

    t = partial(translate, language=language)

    metric_labels = _translate_labels(
        METRIC_LABELS,
        language,
    )

    group_by_labels = _translate_labels(
        GROUP_BY_LABELS,
        language,
    )

    sort_labels = _translate_labels(
        SORT_LABELS,
        language,
    )

    st.subheader(t("query.title"))

    st.caption(t("query.description"))

    with st.container(
        border=True,
        key="query_builder_panel",
    ):

        metric = st.selectbox(
            t("query.metric"),
            options=list(METRIC_LABELS),
            format_func=metric_labels.__getitem__,
            key="query_metric",
        )

        group_by = st.selectbox(
            t("query.group_by"),
            options=list(GROUP_BY_LABELS),
            format_func=group_by_labels.__getitem__,
            key="query_group_by",
        )

        country = st.text_input(
            t("query.country_filter"),
            max_chars=MAX_FILTER_LENGTH,
            placeholder=t(
                "query.example",
                value="France",
            ),
            key="query_country",
        )

        stock_code = st.text_input(
            t("query.stock_code_filter"),
            max_chars=MAX_FILTER_LENGTH,
            placeholder=t(
                "query.example",
                value="85048",
            ),
            key="query_stock_code",
        )

        sort_direction = st.selectbox(
            t("query.sort_order"),
            options=list(SORT_LABELS),
            format_func=sort_labels.__getitem__,
            key="query_sort_direction",
        )

        limit = st.number_input(
            t("query.result_limit"),
            min_value=1,
            max_value=MAX_QUERY_LIMIT,
            step=1,
            key="query_limit",
        )

        submitted = st.button(
            t("query.run"),
            type="primary",
            key="run_query",
        )

    # Keep a separate snapshot that is not tied to widget lifetime.
    # Retain raw draft filters; normalize them only when executing.
    st.session_state[QUERY_PREFERENCES_KEY] = {
        "query_metric": metric,
        "query_group_by": group_by,
        "query_country": country,
        "query_stock_code": stock_code,
        "query_sort_direction": sort_direction,
        "query_limit": int(limit),
    }

    if not submitted:
        return None

    return build_query_plan(
        metric=metric,
        group_by=group_by,
        country=country,
        stock_code=stock_code,
        sort_direction=sort_direction,
        limit=int(limit),
    )


def build_query_result_frame(
    result: dict,
) -> pd.DataFrame | None:
    """Convert a structured query response into a table."""

    columns = result.get("columns")
    rows = result.get("rows")

    if not isinstance(columns, list) or not columns:
        return None

    if any(
        not isinstance(column, str)
        or column not in RESULT_COLUMN_LABELS
        for column in columns
    ):
        return None

    if len(columns) != len(set(columns)):
        return None

    if not isinstance(rows, list):
        return None

    expected_columns = set(columns)

    if any(
        not isinstance(row, dict)
        or set(row) != expected_columns
        for row in rows
    ):
        return None

    return pd.DataFrame(
        rows,
        columns=columns,
    )


def render_query_results(
    result: dict,
    language: str = DEFAULT_LANGUAGE,
) -> None:
    """Render localized results of an analytical query."""

    t = partial(translate, language=language)

    st.subheader(t("query.results"))

    frame = build_query_result_frame(result)

    if frame is None:
        st.error(t("query.invalid_result"))
        return

    st.caption(
        t(
            "query.returned_rows",
            count=format_number(
                len(frame),
                language=language,
            ),
        )
    )

    if frame.empty:
        st.info(t("query.empty_result"))

    else:
        column_labels = _translate_labels(
            RESULT_COLUMN_LABELS,
            language,
        )

        display_frame = frame.rename(
            columns=column_labels,
        )

        numeric_formats = {
            column_labels[column]: (
                "{:,.2f}"
                if column == "total_revenue"
                else "{:,}"
            )
            for column in frame.columns
            if column in METRIC_LABELS
        }

        decimal_separator, thousands_separator = (
            get_number_separators(language)
        )

        styled_frame = display_frame.style.format(
            formatter=numeric_formats,
            na_rep=MISSING_VALUE,
            decimal=decimal_separator,
            thousands=thousands_separator,
        )

        st.dataframe(
            styled_frame,
            width="stretch",
            hide_index=True,
        )

    with st.expander(t("query.executed_plan")):
        st.json(result.get("query_plan", {}))

    with st.expander(t("query.metadata")):
        st.json(result.get("metadata", {}))
