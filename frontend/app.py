"""Main Streamlit application for InsightAI."""

import hashlib

import streamlit as st

from frontend.api_client import (
    APIClientError,
    InsightAPIClient,
)

from frontend.components import (
    render_sales_kpis,
    render_monthly_revenue,
    render_daily_revenue,
    render_monthly_orders,
    render_rankings,
    render_data_quality,
)

from frontend.query_builder import (
    render_query_builder,
    render_query_results,
)

ENGINE_LABELS = {
    "pandas": "Pandas",
    "duckdb": "DuckDB",
}


def initialize_session_state() -> None:
    """Initialize dashboard session values."""

    defaults = {
        "api_status": None,
        "analysis_selection": None,
        "analysis_report": None,
        "analysis_error": None,
        "query_selection": None,
        "query_result": None,
        "query_error": None,
    }

    for key, value in defaults.items():
        st.session_state.setdefault(key, value)


def reset_analysis(
    selection: tuple[str, str, str] | None = None,
) -> None:
    """Clear results from a previous analysis."""

    st.session_state["analysis_selection"] = selection
    st.session_state["analysis_report"] = None
    st.session_state["analysis_error"] = None

def reset_query(
    selection: tuple[str, str] | None = None,
) -> None:
    """Clear results from a previous analytical query."""

    st.session_state["query_selection"] = selection
    st.session_state["query_result"] = None
    st.session_state["query_error"] = None


def render_query_tab(
    client: InsightAPIClient,
    filename: str,
    content: bytes,
) -> None:
    """Render the query builder and manage query execution."""

    plan = render_query_builder()

    if plan is not None:
        reset_query(
            st.session_state["query_selection"]
        )

        try:
            with st.spinner("Executing query..."):
                result = client.query_dataset(
                    filename,
                    content,
                    plan,
                )

            st.session_state["query_result"] = result

        except APIClientError as exc:
            st.session_state["query_error"] = exc.detail

    result = st.session_state["query_result"]
    error = st.session_state["query_error"]

    if error is not None:
        st.error(error)

    elif result is not None:
        st.caption(
            "Results reflect the last submitted query."
        )

        render_query_results(result)

def main() -> None:
    """Render the InsightAI dashboard."""

    st.set_page_config(
        page_title="InsightAI",
        page_icon="📊",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    initialize_session_state()

    client = InsightAPIClient()

    with st.sidebar:
        st.title("InsightAI")
        st.caption("Intelligent Data Analysis Platform")

        st.divider()

        st.subheader("Backend Status")

        if st.button("Check API status"):
            try:
                health = client.get_health()

                if health.get("status") == "healthy":
                    st.session_state["api_status"] = (
                        "healthy",
                        "Last check: API connected",
                    )

                else:
                    st.session_state["api_status"] = (
                        "warning",
                        "Unexpected API status.",
                    )

            except APIClientError as exc:
                st.session_state["api_status"] = (
                    "error",
                    exc.detail,
                )

        api_status = st.session_state["api_status"]

        if api_status is not None:
            status, message = api_status

            if status == "healthy":
                st.success(message)

            elif status == "warning":
                st.warning(message)

            else:
                st.error(message)

        st.divider()

        st.subheader("Data Source")

        uploaded_file = st.file_uploader(
            "Upload a dataset",
            type=["csv", "xlsx"],
        )

        engine = st.selectbox(
            "Analytics engine",
            options=list(ENGINE_LABELS),
            format_func=ENGINE_LABELS.__getitem__,
        )

        analyze_clicked = st.button(
            "Run analysis",
            type="primary",
            disabled=uploaded_file is None,
        )

    st.title("Sales Overview")
    st.caption(
        "Explore retail data and discover "
        "actionable business insights."
    )

    if uploaded_file is None:
        reset_analysis()
        reset_query()

        st.info(
            "Upload a CSV or XLSX dataset "
            "from the sidebar to begin."
        )

        return

    content = uploaded_file.getvalue()

    dataset_selection = (
        uploaded_file.name,
        hashlib.sha256(content).hexdigest(),
    )

    selection = (
        *dataset_selection,
        engine,
    )

    if st.session_state["analysis_selection"] != selection:
        reset_analysis(selection)

    if st.session_state["query_selection"] != dataset_selection:
        reset_query(dataset_selection)

    if analyze_clicked:
        reset_analysis(selection)

        try:
            with st.spinner("Analyzing dataset..."):
                report = client.analyze_dataset(
                    uploaded_file.name,
                    content,
                    engine=engine,
                )

            st.session_state["analysis_report"] = report

        except APIClientError as exc:
            st.session_state["analysis_error"] = exc.detail

    report = st.session_state["analysis_report"]
    error = st.session_state["analysis_error"]

    sales_tab, quality_tab, query_tab = st.tabs(
        [
            "Sales Analytics",
            "Data Quality",
            "Query Builder",
        ]
    )

    with sales_tab:

        if error is not None:
            st.error(error)

        elif report is not None:
            st.success("Analysis completed successfully.")

            st.caption(
                f"Analytics engine: {ENGINE_LABELS[engine]}"
            )

            sales_metrics = report.get("sales_metrics")

            if isinstance(sales_metrics, dict):
                render_sales_kpis(sales_metrics)
                render_monthly_revenue(sales_metrics)
                render_daily_revenue(sales_metrics)
                render_monthly_orders(sales_metrics)
                render_rankings(sales_metrics)

            else:
                st.warning("Sales metrics are unavailable.")

        else:
            st.info("Select Run analysis to begin.")

    with quality_tab:

        if report is not None:
            render_data_quality(report)

            with st.expander("Dataset Metadata"):
                st.json(report.get("metadata", {}))

        else:
            st.info(
                "Run analysis to view data quality metrics."
            )

    with query_tab:
        render_query_tab(
            client,
            uploaded_file.name,
            content,
        )

if __name__ == "__main__":
    main()
