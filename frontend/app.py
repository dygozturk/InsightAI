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

        st.info(
            "Upload a CSV or XLSX dataset "
            "from the sidebar to begin."
        )

        return

    content = uploaded_file.getvalue()

    selection = (
        uploaded_file.name,
        hashlib.sha256(content).hexdigest(),
        engine,
    )

    if st.session_state["analysis_selection"] != selection:
        reset_analysis(selection)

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

    if error is not None:
        st.error(error)

    elif report is not None:
        st.success("Analysis completed successfully.")

        st.caption(
            f"Analytics engine: {ENGINE_LABELS[engine]}"
        )

        sales_tab, quality_tab = st.tabs(
            ["Sales Analytics", "Data Quality"]
        )

        with sales_tab:
            sales_metrics = report.get("sales_metrics")

            if isinstance(sales_metrics, dict):
                render_sales_kpis(sales_metrics)
                render_monthly_revenue(sales_metrics)
                render_daily_revenue(sales_metrics)
                render_monthly_orders(sales_metrics)
                render_rankings(sales_metrics)

            else:
                st.warning("Sales metrics are unavailable.")

        with quality_tab:
            render_data_quality(report)

        with st.expander("Dataset Metadata"):
            st.json(report.get("metadata", {}))

    else:
        st.info("Select Run analysis to begin.")


if __name__ == "__main__":
    main()
