"""Main Streamlit application for InsightAI."""

import hashlib

from functools import partial

import streamlit as st
from streamlit.delta_generator import DeltaGenerator

from frontend.api_client import (
    APIClientError,
    InsightAPIClient,
)

from frontend.components import (
    render_sales_kpis,
    render_overview_secondary_kpis,
    render_monthly_revenue,
    render_daily_revenue,
    render_monthly_orders,
    render_overview_revenue_trend,
    render_overview_mini_trend,
    render_top_revenue_products,
    render_top_selling_products,
    render_top_revenue_customers,
    render_customer_distribution,
    render_customer_performance,
    render_data_quality,
)

from frontend.error_messages import translate_api_error

from frontend.i18n import (
    DEFAULT_LANGUAGE,
    LANGUAGE_LABELS,
    translate,
)

from frontend.navigation import (
    ASSISTANT_PAGE,
    DEFAULT_PAGE,
    NAVIGATION_SECTIONS,
    normalize_page,
)

from frontend.theme import (
    DEFAULT_THEME,
    DashboardTheme,
    ThemeMode,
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
        "active_page": DEFAULT_PAGE,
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

    st.session_state["active_page"] = normalize_page(
        st.session_state["active_page"]
    )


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


def activate_page(page_id: str) -> None:
    """Change the active destination without clearing analysis state."""

    st.session_state["active_page"] = normalize_page(page_id)


def render_navigation(language: str) -> None:
    """Render available destinations and disabled future features."""

    t = partial(translate, language=language)
    active_page = st.session_state["active_page"]

    with st.container(key="dashboard_navigation"):
        for section in NAVIGATION_SECTIONS:
            section_id = section.label_key.rsplit(".", 1)[-1]

            with st.container(key=f"navigation_group_{section_id}"):
                with st.container(key=f"navigation_heading_{section_id}"):
                    st.markdown(t(section.label_key))

                for page in section.pages:
                    st.button(
                        t(page.label_key),
                        key=f"nav_{page.page_id}",
                        icon=page.icon,
                        type=(
                            "primary"
                            if page.page_id == active_page
                            else "secondary"
                        ),
                        width="stretch",
                        disabled=not page.available,
                        help=None if page.available else t("nav.coming_soon"),
                        on_click=activate_page,
                        args=(page.page_id,),
                    )

    with st.container(key="navigation_assistant"):
        st.button(
            t(ASSISTANT_PAGE.label_key),
            key=f"nav_{ASSISTANT_PAGE.page_id}",
            icon=ASSISTANT_PAGE.icon,
            width="stretch",
            disabled=not ASSISTANT_PAGE.available,
            help=t("nav.coming_soon"),
        )


def set_theme_mode(mode: ThemeMode) -> None:
    """Update appearance without changing analysis or query state."""

    st.session_state["theme_mode"] = mode


def render_api_control(
    client: InsightAPIClient,
    language: str,
) -> None:
    """Keep the API check and its latest result in a compact popover."""

    t = partial(translate, language=language)

    with st.popover(
        "API",
        icon=":material/dns:",
        help=t("sidebar.backend_status"),
        key="header_api",
        width="content",
        size="small",
    ):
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


def render_page_header(
    page_id: str,
    language: str,
    theme: DashboardTheme,
    client: InsightAPIClient,
) -> DeltaGenerator:
    """Render the compact heading and return its analysis-status slot."""

    t = partial(translate, language=language)

    with st.container(key="page_heading"):
        with st.container(
            key="page_header_row",
            horizontal=True,
            horizontal_alignment="distribute",
            vertical_alignment="top",
            gap="small",
        ):
            with st.container(key="page_header_title", width="content"):
                st.title(t(f"nav.{page_id}"))

            with st.container(
                key="header_toolbar",
                width="content",
                horizontal=True,
                horizontal_alignment="right",
                vertical_alignment="center",
                gap="small",
                border=False,
            ):
                for mode, icon in (
                    ("light", ":material/light_mode:"),
                    ("dark", ":material/dark_mode:"),
                ):
                    label = t(f"theme.{mode}")

                    with st.container(
                        key=f"theme_control_{mode}",
                        width=34,
                    ):
                        st.button(
                            label,
                            icon=icon,
                            key=f"theme_{mode}",
                            help=label,
                            type="primary" if theme.mode == mode else "secondary",
                            width="stretch",
                            size="small",
                            wrap=False,
                            on_click=set_theme_mode,
                            args=(mode,),
                        )

                with st.container(key="header_language", width=68):
                    with st.popover(
                        language.upper(),
                        help=t("sidebar.language"),
                        key="header_language_menu",
                        width="stretch",
                        size="small",
                    ):
                        st.radio(
                            t("sidebar.language"),
                            options=list(LANGUAGE_LABELS),
                            format_func=str.upper,
                            key="language",
                            label_visibility="collapsed",
                        )

                render_api_control(client, language)

        with st.container(
            key="page_header_metadata",
            horizontal=True,
            horizontal_alignment="left",
            vertical_alignment="center",
            gap="small",
        ):
            if page_id == "overview":
                with st.container(key="page_header_caption", width="content"):
                    st.markdown(t("dashboard.caption"))

            with st.container(key="page_header_status", width="content"):
                return st.empty()


def render_overview_trends(
    sales_metrics: dict,
    language: str,
    theme: DashboardTheme,
) -> None:
    """Compose the trends, rankings and customer cards on Overview."""

    revenue_column, mini_column = st.columns([1.15, 1], gap="small")

    with revenue_column, st.container(
        key="overview_trend_revenue", border=True,
    ):
        render_overview_revenue_trend(
            sales_metrics, language=language, theme=theme,
        )

    with mini_column, st.container(key="overview_mini_grid", gap="small"):
        for row in (
            ("monthly_orders", "monthly_units_sold"),
            ("monthly_aov", "monthly_revenue_growth"),
        ):
            for column, data_key in zip(
                st.columns(2, gap="small"), row, strict=True,
            ):
                with column, st.container(
                    key=f"overview_trend_mini_{data_key}", border=True,
                ):
                    render_overview_mini_trend(
                        sales_metrics, data_key, language=language, theme=theme,
                    )

    with st.container(key="overview_trend_note"):
        st.caption(translate("chart.overview_mini_note", language))

    for column, (key, renderer) in zip(
        st.columns(2, gap="small"),
        (
            ("top_products", render_top_revenue_products),
            ("top_selling", render_top_selling_products),
        ),
        strict=True,
    ):
        with column, st.container(
            key=f"overview_trend_{key}", border=True,
        ):
            renderer(
                sales_metrics, language=language, theme=theme, compact=True,
            )

    left, right = st.columns(2, gap="small")
    with left, st.container(key="overview_trend_customer_distribution", border=True):
        render_customer_distribution(sales_metrics, language=language, theme=theme)
    with right, st.container(key="overview_trend_customer_performance", border=True):
        render_customer_performance(sales_metrics, language=language)


def render_analytics_view(
    page_id: str,
    sales_metrics: dict,
    language: str,
    theme: DashboardTheme,
) -> None:
    """Render only the charts belonging to the selected analysis page."""

    if page_id in ("overview", "sales"):
        with st.container(key="sales_kpis"):
            render_sales_kpis(sales_metrics, language=language)

        if page_id == "overview":
            with st.container(key="overview_secondary_kpis"):
                render_overview_secondary_kpis(
                    sales_metrics,
                    language=language,
                )

        if page_id == "overview":
            render_overview_trends(sales_metrics, language, theme)

        else:
            render_monthly_revenue(
                sales_metrics, language=language, theme=theme,
            )

            left, right = st.columns(2)

            with left:
                render_daily_revenue(
                    sales_metrics, language=language, theme=theme,
                )

            with right:
                render_monthly_orders(
                    sales_metrics, language=language, theme=theme,
                )

    elif page_id == "products":
        left, right = st.columns(2)

        with left:
            render_top_revenue_products(
                sales_metrics, language=language, theme=theme,
            )

        with right:
            render_top_selling_products(
                sales_metrics, language=language, theme=theme,
            )

    else:
        # The normalized remaining analytics destination is customers.
        render_top_revenue_customers(
            sales_metrics, language=language, theme=theme,
        )


def render_query_page(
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
    active_page = st.session_state["active_page"]

    theme = get_theme(
        st.session_state["theme_mode"]
    )

    st.html(build_dashboard_styles(theme))

    t = partial(translate, language=language)

    client = InsightAPIClient()

    with st.sidebar, st.container(key="sidebar_shell"):
        with st.container(key="sidebar_brand"):
            st.title("InsightAI")
            st.markdown(t("app.tagline"))

        with st.container(key="sidebar_dataset"):
            with st.popover(
                t("sidebar.dataset_panel"),
                icon=":material/upload_file:",
                key="sidebar_dataset_menu",
                width="stretch",
                size="small",
            ):
                with st.container(key="dataset_popup_content", gap="small"):
                    uploaded_file = st.file_uploader(
                        t("sidebar.upload_dataset"),
                        type=["csv", "xlsx"],
                        key="dataset_upload",
                        label_visibility="collapsed",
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
                        width="stretch",
                        size="small",
                    )

            if uploaded_file is not None:
                st.caption(uploaded_file.name)

        render_navigation(language)

    analysis_status = render_page_header(active_page, language, theme, client)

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

    if active_page == "query":
        render_query_page(
            client,
            uploaded_file.name,
            content,
            language=language,
        )

        return

    if error is not None:
        st.error(
            translate_api_error(
                *error,
                language=language,
            )
        )

        return

    if report is None:
        prompt = (
            "analysis.quality_prompt"
            if active_page == "quality"
            else "analysis.start_prompt"
        )
        st.info(t(prompt))

        return

    analysis_status.caption(
        t("analysis.completed")
        + " · "
        + t("analysis.engine", engine=ENGINE_LABELS[engine])
    )

    if active_page == "quality":
        render_data_quality(
            report,
            language=language,
            theme=theme,
        )

        with st.expander(t("dataset.metadata")):
            st.json(report.get("metadata", {}))

        return

    sales_metrics = report.get("sales_metrics")

    if not isinstance(sales_metrics, dict):
        st.warning(t("analysis.sales_unavailable"))

        return

    render_analytics_view(
        active_page,
        sales_metrics,
        language=language,
        theme=theme,
    )


if __name__ == "__main__":
    main()
