"""Structured query builder for the InsightAI dashboard."""

import pandas as pd
import streamlit as st


METRIC_LABELS = {
    "total_revenue": "Total Revenue",
    "total_orders": "Total Orders",
    "total_units_sold": "Units Sold",
    "row_count": "Row Count",
}

GROUP_BY_LABELS = {
    "none": "No grouping",
    "country": "Country",
    "stock_code": "Stock Code",
}

SORT_LABELS = {
    "desc": "Descending",
    "asc": "Ascending",
}

RESULT_COLUMN_LABELS = {
    **METRIC_LABELS,
    "country": "Country",
    "stock_code": "Stock Code",
}

DEFAULT_QUERY_LIMIT = 100
MAX_QUERY_LIMIT = 1000
MAX_FILTER_LENGTH = 200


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


def render_query_builder() -> dict | None:
    """Render the query form and return a submitted plan."""

    st.subheader("Dynamic Query Builder")

    st.caption(
        "Build analytical queries without writing SQL. "
        "Queries use DuckDB independently of the sales analytics engine."
    )

    with st.form("query_builder_form"):

        metric = st.selectbox(
            "Metric",
            options=list(METRIC_LABELS),
            format_func=METRIC_LABELS.__getitem__,
            key="query_metric",
        )

        group_by = st.selectbox(
            "Group by",
            options=list(GROUP_BY_LABELS),
            format_func=GROUP_BY_LABELS.__getitem__,
            key="query_group_by",
        )

        country = st.text_input(
            "Country filter",
            max_chars=MAX_FILTER_LENGTH,
            placeholder="Example: France",
            key="query_country",
        )

        stock_code = st.text_input(
            "Stock code filter",
            max_chars=MAX_FILTER_LENGTH,
            placeholder="Example: 85048",
            key="query_stock_code",
        )

        sort_direction = st.selectbox(
            "Sort order",
            options=list(SORT_LABELS),
            format_func=SORT_LABELS.__getitem__,
            key="query_sort_direction",
        )

        limit = st.number_input(
            "Result limit",
            min_value=1,
            max_value=MAX_QUERY_LIMIT,
            value=DEFAULT_QUERY_LIMIT,
            step=1,
            key="query_limit",
        )

        submitted = st.form_submit_button(
            "Run query",
            type="primary",
        )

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


def render_query_results(result: dict) -> None:
    """Render the results of an executed analytical query."""

    st.subheader("Query Results")

    frame = build_query_result_frame(result)

    if frame is None:
        st.error("Invalid query result format.")
        return

    st.caption(
        f"Returned rows: {len(frame):,}"
    )

    if frame.empty:
        st.info("No rows match the executed query.")

    else:
        display_frame = frame.rename(
            columns=RESULT_COLUMN_LABELS,
        )

        st.dataframe(
            display_frame,
            width="stretch",
            hide_index=True,
        )

    with st.expander("Executed Query Plan"):
        st.json(result.get("query_plan", {}))

    with st.expander("Query Metadata"):
        st.json(result.get("metadata", {}))
