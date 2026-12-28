"""Main Streamlit application for InsightAI."""

import hashlib

from functools import partial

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

from frontend.error_messages import translate_api_error

from frontend.i18n import (
    DEFAULT_LANGUAGE,
    LANGUAGE_LABELS,
    translate,
)

from frontend.theme import (
    DEFAULT_THEME,
    get_theme,
)

from frontend.styles import build_dashboard_styles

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
        "language": DEFAULT_LANGUAGE,
        "theme_mode": DEFAULT_THEME,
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
    language: str = DEFAULT_LANGUAGE,
) -> None:
    """Render the query builder and manage query execution."""

    t = partial(translate, language=language)

    plan = render_query_builder(
        language=language,
    )

    if plan is not None:
        reset_query(
            st.session_state["query_selection"]
        )

        try:
            with st.spinner(t("query.executing")):
                result = client.query_dataset(
                    filename,
                    content,
                    plan,
                )

            st.session_state["query_result"] = result

        except APIClientError as exc:
            st.session_state["query_error"] = (
                exc.code,
                exc.detail,
            )

    result = st.session_state["query_result"]
    error = st.session_state["query_error"]

    if error is not None:
        st.error(
            translate_api_error(
                *error,
                language=language,
            )
        )

    elif result is not None:
        st.caption(t("query.last_result"))

        render_query_results(
            result,
            language=language,
        )


def main() -> None:
    """Render the InsightAI dashboard."""

    st.set_page_config(
        page_title="InsightAI",
        page_icon="📊",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    initialize_session_state()

    language = st.session_state["language"]

    theme = get_theme(
        st.session_state["theme_mode"]
    )

    st.html(build_dashboard_styles(theme))

    t = partial(translate, language=language)

    client = InsightAPIClient()

    with st.sidebar:
        st.title("InsightAI")
        st.caption(t("app.tagline"))

        st.selectbox(
            t("sidebar.language"),
            options=list(LANGUAGE_LABELS),
            format_func=LANGUAGE_LABELS.__getitem__,
            key="language",
        )

        st.selectbox(
            t("sidebar.theme"),
            options=["light", "dark"],
            format_func=lambda mode: t(f"theme.{mode}"),
            key="theme_mode",
        )

        st.divider()

        st.subheader(t("sidebar.backend_status"))

        if st.button(
            t("sidebar.check_api_status"),
            key="check_api_status",
        ):
            try:
                health = client.get_health()

                if health.get("status") == "healthy":
                    st.session_state["api_status"] = (
                        "healthy",
                        "status.api_connected",
                    )

                else:
                    st.session_state["api_status"] = (
                        "warning",
                        "status.api_unexpected",
                    )

            except APIClientError as exc:
                st.session_state["api_status"] = (
                    "error",
                    (exc.code, exc.detail),
                )

        api_status = st.session_state["api_status"]

        if api_status is not None:
            status, message = api_status

            if status == "healthy":
                st.success(t(message))

            elif status == "warning":
                st.warning(t(message))

            else:
                st.error(
                    translate_api_error(
                        *message,
                        language=language,
                    )
                )

        st.divider()

        st.subheader(t("sidebar.data_source"))

        uploaded_file = st.file_uploader(
            t("sidebar.upload_dataset"),
            type=["csv", "xlsx"],
            key="dataset_upload",
        )

        engine = st.selectbox(
            t("sidebar.analytics_engine"),
            options=list(ENGINE_LABELS),
            format_func=ENGINE_LABELS.__getitem__,
            key="analytics_engine",
        )

        analyze_clicked = st.button(
            t("sidebar.run_analysis"),
            type="primary",
            disabled=uploaded_file is None,
            key="run_analysis",
        )

    st.title(t("dashboard.title"))
    st.caption(t("dashboard.caption"))

    if uploaded_file is None:
        reset_analysis()
        reset_query()

        st.info(t("dashboard.upload_prompt"))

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
            with st.spinner(t("analysis.running")):
                report = client.analyze_dataset(
                    uploaded_file.name,
                    content,
                    engine=engine,
                )

            st.session_state["analysis_report"] = report

        except APIClientError as exc:
            st.session_state["analysis_error"] = (
                exc.code,
                exc.detail,
            )

    report = st.session_state["analysis_report"]
    error = st.session_state["analysis_error"]

    sales_tab, quality_tab, query_tab = st.tabs(
        [
            t("tab.sales"),
            t("tab.quality"),
            t("tab.query"),
        ]
    )

    with sales_tab:

        if error is not None:
            st.error(
                translate_api_error(
                    *error,
                    language=language,
                )
            )

        elif report is not None:
            st.success(t("analysis.completed"))

            st.caption(
                t(
                    "analysis.engine",
                    engine=ENGINE_LABELS[engine],
                )
            )

            sales_metrics = report.get("sales_metrics")

            if isinstance(sales_metrics, dict):
                with st.container(key="sales_kpis"):
                    render_sales_kpis(
                        sales_metrics,
                        language=language,
                    )

                render_monthly_revenue(
                    sales_metrics,
                    language=language,
                    theme=theme,
                )

                render_daily_revenue(
                    sales_metrics,
                    language=language,
                    theme=theme,
                )

                render_monthly_orders(
                    sales_metrics,
                    language=language,
                    theme=theme,
                )

                render_rankings(
                    sales_metrics,
                    language=language,
                    theme=theme,
                )

            else:
                st.warning(t("analysis.sales_unavailable"))

        else:
            st.info(t("analysis.start_prompt"))

    with quality_tab:

        if report is not None:
            render_data_quality(
                report,
                language=language,
                theme=theme,
            )

            with st.expander(t("dataset.metadata")):
                st.json(report.get("metadata", {}))

        else:
            st.info(t("analysis.quality_prompt"))

    with query_tab:
        render_query_tab(
            client,
            uploaded_file.name,
            content,
            language=language,
        )


if __name__ == "__main__":
    main()
