"""Build the dashboard's theme-dependent presentation stylesheet."""

from frontend.theme import DashboardTheme


def _build_kpi_palette_overrides(theme: DashboardTheme) -> str:
    """Apply explicit secondary card colors when the theme defines them."""
    if not theme.secondary_kpi_colors:
        return ""

    column_rules = "\n".join(
        f"""[data-testid="stApp"] .st-key-overview_secondary_kpis
    [data-testid="stHorizontalBlock"] >
    :is([data-testid="stColumn"], [data-testid="column"]):nth-child({index}) {{
    --insight-secondary-background: {pair.background};
    --insight-secondary-text: {pair.foreground};
}}"""
        for index, pair in enumerate(theme.secondary_kpi_colors, start=1)
    )

    return f"""
/* Explicit secondary KPI palette; themes without it keep the original mix. */
{column_rules}

[data-testid="stApp"] .st-key-sales_kpis [data-testid="stMetric"] {{
    --insight-metric-ink: var(--insight-card-text, var(--insight-text));
}}

[data-testid="stApp"] .st-key-overview_secondary_kpis [data-testid="stMetric"] {{
    --insight-metric-ink: var(--insight-secondary-text, var(--insight-text));
    background-color: var(--insight-secondary-background, var(--insight-surface)) !important;
    border-color: var(--insight-border) !important;
    color: var(--insight-metric-ink) !important;
}}

/* Recolor the label, native icon and value, not future delta indicators. */
[data-testid="stApp"] :is(.st-key-sales_kpis, .st-key-overview_secondary_kpis)
    [data-testid="stMetric"] :is(
        [data-testid="stMetricLabel"], [data-testid="stMetricLabel"] *,
        [data-testid="stMetricValue"], [data-testid="stMetricValue"] *,
        [data-testid="stIconMaterial"]
    ):not([data-testid="stMetricDelta"] *) {{
    color: var(--insight-metric-ink) !important;
}}
"""


def _build_light_surface_styles(theme: DashboardTheme) -> str:
    """Add restrained surface separation only in the light appearance."""
    if theme.mode != "light":
        return ""

    return """
/* Light-only surface elevation; leave surrounding notes and KPIs flat. */
[data-testid="stApp"]
    [class*="st-key-overview_trend_"]:not(.st-key-overview_trend_note) {
    border-color: color-mix(in srgb, var(--insight-border) 85%, var(--insight-text)) !important;
    box-shadow: 0 1px 3px rgba(41, 59, 80, 0.08),
        0 5px 14px rgba(41, 59, 80, 0.11);
}

@media (min-width: 769px) {
    [data-testid="stApp"] [data-testid="stSidebar"] {
        border-right-color: color-mix(in srgb, var(--insight-border) 80%, var(--insight-text));
        box-shadow: 3px 0 12px rgba(41, 59, 80, 0.10);
    }
}

/* Give the active destination and upload control a subtle raised edge. */
[data-testid="stApp"] .st-key-dashboard_navigation :is(
    [data-testid="stBaseButton-primary"], button[kind="primary"]
):not(:disabled),
[data-testid="stSidebar"] .st-key-sidebar_dataset :is(
    [data-testid="stPopoverButton"], [data-testid="stPopover"] > button
) {
    box-shadow: 0 1px 3px rgba(41, 59, 80, 0.10);
}
"""


def build_dashboard_styles(theme: DashboardTheme) -> str:
    """Return a CSS-only HTML fragment for the selected dashboard theme."""

    return f"""<style>
:root {{
    --insight-background: {theme.background};
    --insight-sidebar: {theme.sidebar};
    --insight-surface: {theme.surface};
    --insight-border: {theme.border};
    --insight-text: {theme.text};
    --insight-muted: {theme.muted_text};
    --insight-accent: {theme.accent};
    --insight-header: {theme.header};
    --insight-nav-background: {theme.navigation.background};
    --insight-nav-text: {theme.navigation.foreground};
    --insight-assistant-background: {theme.assistant.background};
    --insight-assistant-text: {theme.assistant.foreground};
    --insight-primary-background: {theme.kpi_colors[0].background};
    --insight-primary-text: {theme.kpi_colors[0].foreground};
    --insight-kpi-1-background: {theme.kpi_colors[0].background};
    --insight-kpi-1-text: {theme.kpi_colors[0].foreground};
    --insight-kpi-2-background: {theme.kpi_colors[1].background};
    --insight-kpi-2-text: {theme.kpi_colors[1].foreground};
    --insight-kpi-3-background: {theme.kpi_colors[2].background};
    --insight-kpi-3-text: {theme.kpi_colors[2].foreground};
    --insight-kpi-4-background: {theme.kpi_colors[3].background};
    --insight-kpi-4-text: {theme.kpi_colors[3].foreground};
    --insight-font: Manrope, "Segoe UI", Aptos, system-ui, sans-serif;
    color-scheme: {theme.mode};
}}

/* Application shell */
:is([data-testid="stApp"], [data-testid="stAppViewContainer"],
    [data-testid="stMain"]) {{
    background-color: var(--insight-background);
    color: var(--insight-text);
    font-family: var(--insight-font);
}}

[data-testid="stHeader"] {{
    background-color: var(--insight-background);
    border-bottom: none;
    color: var(--insight-text);
}}

[data-testid="stHeader"] button {{
    color: var(--insight-text);
}}

[data-testid="stSidebar"] {{
    background-color: var(--insight-sidebar);
    border-right: 1px solid var(--insight-border);
    color: var(--insight-text);
}}

[data-testid="stSidebarContent"] {{
    background-color: var(--insight-sidebar);
}}

[data-testid="stMainBlockContainer"] {{
    max-width: 1600px;
    padding-top: 4.25rem;
    padding-inline: clamp(1rem, 2.5vw, 2.75rem);
    padding-bottom: 2.5rem;
}}

/* Readable typography; retain native semantic alert colors. */
[data-testid="stApp"] :is(h1, h2, h3, h4) {{
    font-family: var(--insight-font);
    color: var(--insight-text);
    font-weight: 650;
    letter-spacing: -0.015em;
}}

[data-testid="stApp"] :is(
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stWidgetLabel"] p,
    [data-testid="stMetricLabel"] p,
    [data-testid="stMetricValue"]
):not([data-testid="stAlert"] *) {{
    color: var(--insight-text);
    font-family: var(--insight-font);
}}

[data-testid="stApp"] [data-testid="stCaptionContainer"],
[data-testid="stApp"] [data-testid="stCaptionContainer"] p,
[data-testid="stApp"] [data-testid="stCaptionContainer"] span {{
    color: var(--insight-muted) !important;
    opacity: 1 !important;
    font-family: var(--insight-font);
}}

[data-testid="stApp"] hr {{
    border-color: var(--insight-border);
}}

[data-testid="stSidebar"] hr {{
    margin-block: 0.75rem !important;
}}

/* Shared neutral card surfaces */
[data-testid="stMetric"],
[data-testid="stForm"],
[data-testid="stExpander"] details {{
    background-color: var(--insight-surface);
    color: var(--insight-text);
    border-color: var(--insight-border);
    border-radius: 14px;
}}

[data-testid="stExpander"] summary {{
    color: var(--insight-text);
}}

/* Sales KPI row only. Other metric groups retain neutral surfaces. */
.st-key-sales_kpis [data-testid="stHorizontalBlock"] >
    :is([data-testid="stColumn"], [data-testid="column"]):nth-child(1) {{
    --insight-card-background: var(--insight-kpi-1-background);
    --insight-card-text: var(--insight-kpi-1-text);
}}

.st-key-sales_kpis [data-testid="stHorizontalBlock"] >
    :is([data-testid="stColumn"], [data-testid="column"]):nth-child(2) {{
    --insight-card-background: var(--insight-kpi-2-background);
    --insight-card-text: var(--insight-kpi-2-text);
}}

.st-key-sales_kpis [data-testid="stHorizontalBlock"] >
    :is([data-testid="stColumn"], [data-testid="column"]):nth-child(3) {{
    --insight-card-background: var(--insight-kpi-3-background);
    --insight-card-text: var(--insight-kpi-3-text);
}}

.st-key-sales_kpis [data-testid="stHorizontalBlock"] >
    :is([data-testid="stColumn"], [data-testid="column"]):nth-child(4) {{
    --insight-card-background: var(--insight-kpi-4-background);
    --insight-card-text: var(--insight-kpi-4-text);
}}

.st-key-sales_kpis [data-testid="stMetric"] {{
    background-color: var(--insight-card-background, var(--insight-surface));
    color: var(--insight-card-text, var(--insight-text));
    border: 0;
    border-radius: 18px;
    padding: 1.1rem 1rem;
    min-height: 8rem;
    min-width: 0;
}}

.st-key-sales_kpis [data-testid="stMetricLabel"] {{
    color: var(--insight-card-text, var(--insight-text)) !important;
    min-height: 2.5em;
    height: auto;
    white-space: normal;
    overflow: visible;
}}

.st-key-sales_kpis [data-testid="stMetricLabel"] p {{
    color: var(--insight-card-text, var(--insight-text)) !important;
    font-size: 0.9rem;
    font-weight: 600;
    line-height: 1.3;
    white-space: normal;
    overflow-wrap: anywhere;
    text-overflow: clip;
    opacity: 1;
}}

.st-key-sales_kpis [data-testid="stMetricValue"],
.st-key-sales_kpis [data-testid="stMetricValue"] > div {{
    color: var(--insight-card-text, var(--insight-text)) !important;
    font-size: clamp(1.4rem, 2.2vw, 2.1rem);
    font-weight: 650;
    font-variant-numeric: tabular-nums;
    line-height: 1.2;
    white-space: normal;
    overflow-wrap: anywhere;
    text-overflow: clip;
}}

[data-testid="stApp"] .st-key-sales_kpis [data-testid="stMetricValue"],
[data-testid="stApp"] .st-key-sales_kpis [data-testid="stMetricValue"] * {{
    color: var(--insight-card-text, var(--insight-text)) !important;
}}

/* Overview's second row reuses the first row's palette at a softer intensity. */
.st-key-overview_secondary_kpis [data-testid="stHorizontalBlock"] >
    :is([data-testid="stColumn"], [data-testid="column"]):nth-child(1) {{
    --insight-secondary-color: var(--insight-kpi-1-background);
}}

.st-key-overview_secondary_kpis [data-testid="stHorizontalBlock"] >
    :is([data-testid="stColumn"], [data-testid="column"]):nth-child(2) {{
    --insight-secondary-color: var(--insight-kpi-2-background);
}}

.st-key-overview_secondary_kpis [data-testid="stHorizontalBlock"] >
    :is([data-testid="stColumn"], [data-testid="column"]):nth-child(3) {{
    --insight-secondary-color: var(--insight-kpi-3-background);
}}

.st-key-overview_secondary_kpis [data-testid="stHorizontalBlock"] >
    :is([data-testid="stColumn"], [data-testid="column"]):nth-child(4) {{
    --insight-secondary-color: var(--insight-kpi-4-background);
}}

.st-key-overview_secondary_kpis [data-testid="stMetric"] {{
    background-color: var(--insight-surface);
    background-color: color-mix(
        in srgb, var(--insight-secondary-color, var(--insight-accent)) 25%,
        var(--insight-surface)
    );
    border: 1px solid var(--insight-border);
    border-color: color-mix(
        in srgb, var(--insight-secondary-color, var(--insight-accent)) 45%,
        var(--insight-border)
    );
    color: var(--insight-text);
    border-radius: 14px;
}}

/* Compact metrics without truncating long translated labels or large values. */
[data-testid="stApp"] :is(.st-key-sales_kpis, .st-key-overview_secondary_kpis)
    [data-testid="stMetric"] {{
    box-sizing: border-box;
    padding: 0.45rem 0.7rem !important;
    min-height: 4.35rem;
    height: auto !important;
    min-width: 0;
    border-radius: 12px;
    gap: 0.2rem !important;
}}

[data-testid="stApp"] :is(.st-key-sales_kpis, .st-key-overview_secondary_kpis)
    [data-testid="stMetricLabel"] {{
    min-height: 1.3em;
    height: auto !important;
    white-space: normal;
    overflow: visible;
}}

[data-testid="stApp"] :is(.st-key-sales_kpis, .st-key-overview_secondary_kpis)
    [data-testid="stMetricLabel"] p {{
    font-size: 0.8rem;
    font-weight: 600;
    line-height: 1.3;
    white-space: normal;
    overflow-wrap: anywhere;
    text-overflow: clip;
}}

[data-testid="stApp"] :is(.st-key-sales_kpis, .st-key-overview_secondary_kpis)
    [data-testid="stMetricValue"],
[data-testid="stApp"] :is(.st-key-sales_kpis, .st-key-overview_secondary_kpis)
    [data-testid="stMetricValue"] > div {{
    font-size: clamp(1.2rem, 1.8vw, 1.65rem);
    font-weight: 650;
    font-variant-numeric: tabular-nums;
    line-height: 1.2;
    white-space: normal;
    overflow-wrap: anywhere;
    text-overflow: clip;
}}

[data-testid="stApp"] .st-key-overview_secondary_kpis
    [data-testid="stMetricValue"],
[data-testid="stApp"] .st-key-overview_secondary_kpis
    [data-testid="stMetricValue"] * {{
    color: var(--insight-text) !important;
}}

/* Use compact, normal-flow chart cards. Never overlap a heading with Plotly. */
[class*="st-key-overview_trend_"] {{
    background-color: var(--insight-surface);
    border-color: var(--insight-border) !important;
    border-radius: 14px;
    gap: 0.4rem !important;
}}

[class*="st-key-overview_trend_"] > [data-testid="stVerticalBlock"] {{
    gap: 0.4rem !important;
}}

/* Streamlit reserves space at the element-container level. Reserve a full
   heading line there, not just on the inner h2/h3, and let translations wrap. */
[class*="st-key-overview_trend_"] :is(
    [data-testid="stElementContainer"], .element-container
):has(:is(h2, h3)),
[class*="st-key-overview_trend_"] :is(
    [data-testid="stHeading"], [data-testid="stHeadingWithActionElements"]
) {{
    box-sizing: border-box;
    min-height: 1.65rem !important;
    height: auto !important;
    flex: 0 0 auto !important;
    overflow: visible !important;
}}

[data-testid="stApp"] [class*="st-key-overview_trend_"] :is(h2, h3) {{
    font-size: 1rem;
    line-height: 1.35;
    margin: 0 !important;
    padding: 0 !important;
    white-space: normal;
    overflow-wrap: anywhere;
}}

[class*="st-key-overview_trend_"] :is(
    [data-testid="stElementContainer"], .element-container
):has([data-testid="stPlotlyChart"]) {{
    flex-shrink: 0;
    margin-top: 0.15rem;
}}

[data-testid="stApp"] [class*="st-key-overview_trend_"]
    [data-testid="stCaptionContainer"] p {{
    font-size: 0.75rem;
    line-height: 1.35;
}}

/* Only the four overview mini tiles use the denser typography. */
.st-key-overview_mini_grid,
.st-key-overview_mini_grid > [data-testid="stVerticalBlock"],
[class*="st-key-overview_trend_mini_"],
[class*="st-key-overview_trend_mini_"] > [data-testid="stVerticalBlock"] {{
    gap: 0.25rem !important;
}}

[data-testid="stApp"] [class*="st-key-overview_trend_mini_"] :is(h2, h3) {{
    font-size: 0.87rem;
    line-height: 1.3;
}}

[class*="st-key-overview_trend_mini_"] :is(
    [data-testid="stElementContainer"], .element-container
):has([data-testid="stMarkdownContainer"] p),
[class*="st-key-overview_trend_mini_"] [data-testid="stMarkdownContainer"]:has(p) {{
    height: auto !important;
    min-height: 1.3rem;
    flex-shrink: 0;
    overflow: visible !important;
}}

[data-testid="stApp"] [class*="st-key-overview_trend_mini_"]
    [data-testid="stMarkdownContainer"] p {{
    font-size: 0.72rem;
    line-height: 1.35;
    margin: 0 !important;
    white-space: normal;
}}

[data-testid="stApp"] [class*="st-key-overview_trend_mini_"]
    [data-testid="stMarkdownContainer"] strong {{
    font-size: 1.1rem;
    font-variant-numeric: tabular-nums;
}}

/* The shared explanation is a normal-flow row, not part of a chart card.
   Reserve space on the actual Streamlit wrappers, including wrapped captions. */
.st-key-overview_trend_note {{
    background-color: transparent;
    border: none;
    box-sizing: border-box;
    min-height: 1.65rem;
    height: auto !important;
    flex: 0 0 auto !important;
    padding-block: 0.15rem 0.35rem;
    overflow: visible !important;
}}

.st-key-overview_trend_note :is(
    [data-testid="stVerticalBlock"],
    [data-testid="stElementContainer"], .element-container,
    [data-testid="stCaptionContainer"], [data-testid="stMarkdownContainer"]
) {{
    box-sizing: border-box;
    min-height: 1.1rem;
    height: auto !important;
    flex: 0 0 auto !important;
    overflow: visible !important;
}}

[data-testid="stApp"] .st-key-overview_trend_note [data-testid="stCaptionContainer"] p {{
    font-size: 0.72rem;
    line-height: 1.45;
    margin: 0 !important;
    padding: 0 !important;
    white-space: normal;
    overflow-wrap: anywhere;
}}

/* Keep the detail action in-flow beside the chart title. */
[class*="st-key-chart_heading_"],
[class*="st-key-chart_heading_"] > [data-testid="stHorizontalBlock"] {{
    flex-wrap: nowrap !important;
    align-items: center;
    gap: 0.35rem !important;
    min-width: 0;
    height: auto !important;
    overflow: visible !important;
}}

[data-testid="stApp"] [class*="st-key-chart_heading_"] :is(
    [data-testid="stElementContainer"], .element-container
):has(:is(h2, h3)) {{
    flex: 1 1 auto !important;
    width: auto !important;
    min-width: 0 !important;
    max-width: 100%;
}}

[data-testid="stApp"] [class*="st-key-chart_heading_"] :is(h2, h3) {{
    white-space: normal !important;
    overflow-wrap: break-word;
}}

[class*="st-key-chart_expand_control_"] {{
    flex: 0 0 2rem !important;
    width: 2rem !important;
    min-width: 2rem !important;
}}

[data-testid="stApp"] [class*="st-key-chart_expand_control_"] button {{
    position: relative;
    min-height: 1.75rem !important;
    height: 1.75rem;
    min-width: 0;
    padding: 0.1rem;
    justify-content: center;
    gap: 0;
    border: 1px solid transparent;
    border-radius: 6px;
    color: var(--insight-muted);
    background: transparent;
}}

[data-testid="stApp"] [class*="st-key-chart_expand_control_"] button:hover {{
    color: var(--insight-accent);
    border-color: var(--insight-border);
    background: var(--insight-surface);
}}

/* The button retains its translated accessible name and tooltip. */
[class*="st-key-chart_expand_control_"] button [data-testid="stMarkdownContainer"] {{
    position: absolute !important;
    width: 1px;
    height: 1px;
    overflow: hidden;
    clip-path: inset(50%);
    white-space: nowrap;
}}

/* Suppress only fullscreen actions on Plotly charts, not zoom/reset/download. */
[data-testid="stPlotlyChart"] :is(
    [data-title*="fullscreen" i], [data-title*="full screen" i],
    [title*="fullscreen" i], [title*="full screen" i],
    [aria-label*="fullscreen" i], [aria-label*="full screen" i],
    [data-testid="StyledFullScreenButton"]
),
:is([data-testid="stElementContainer"], .element-container):has(
    [data-testid="stPlotlyChart"]
) button:is(
        [title*="fullscreen" i], [title*="full screen" i],
        [aria-label*="fullscreen" i], [aria-label*="full screen" i]
    ) {{
    display: none !important;
}}

/* The dialog uses the current InsightAI theme rather than the native palette. */
[role="dialog"]:has([class*="st-key-chart_detail_body_"]) {{
    background-color: var(--insight-surface) !important;
    color: var(--insight-text) !important;
    border: 1px solid var(--insight-border);
    border-radius: 14px;
}}

[role="dialog"]:has([class*="st-key-chart_detail_body_"])
    :is(h1, h2, h3, h4, button, [data-testid="stMarkdownContainer"] p) {{
    color: var(--insight-text) !important;
    font-family: var(--insight-font);
}}

[role="dialog"] [class*="st-key-chart_detail_body_"] [data-testid="stCaptionContainer"] p {{
    color: var(--insight-muted) !important;
    font-family: var(--insight-font);
    line-height: 1.4;
}}

/* Customer cards share the overview surfaces and keep all rows in flow. */
:is(.st-key-overview_trend_customer_distribution,
    .st-key-overview_trend_customer_performance) {{
    box-sizing: border-box;
    min-height: 18rem;
    height: auto !important;
    overflow: visible !important;
}}

.st-key-overview_trend_customer_performance :is(
    [data-testid="stElementContainer"], .element-container
):has(.insight-customer-performance) {{
    height: auto !important;
    flex-shrink: 0 !important;
    overflow: visible !important;
}}

/* Reserve the actual caption wrappers for long translations. */
:is(.st-key-overview_trend_customer_distribution,
    .st-key-overview_trend_customer_performance) :is(
    [data-testid="stElementContainer"], .element-container
):has([data-testid="stCaptionContainer"]),
:is(.st-key-overview_trend_customer_distribution,
    .st-key-overview_trend_customer_performance)
    [data-testid="stCaptionContainer"] {{
    min-height: 1.1rem;
    height: auto !important;
    flex-shrink: 0 !important;
    overflow: visible !important;
}}

[data-testid="stApp"] .st-key-overview_trend_customer_performance
    .insight-customer-performance {{
    width: 100%;
    border-collapse: collapse;
    table-layout: auto;
    color: var(--insight-text);
    font-family: var(--insight-font);
    font-size: 0.82rem;
}}

.st-key-overview_trend_customer_performance .insight-customer-performance
    :is(th, td) {{
    padding: 0.65rem 0.1rem;
    border: 0;
    border-bottom: 1px solid var(--insight-border);
    line-height: 1.35;
}}

.st-key-overview_trend_customer_performance .insight-customer-performance th {{
    font-weight: 500;
    text-align: left;
    overflow-wrap: anywhere;
    padding-right: 0.6rem;
}}

.st-key-overview_trend_customer_performance .insight-customer-performance td {{
    font-weight: 650;
    text-align: right;
    font-variant-numeric: tabular-nums;
    overflow-wrap: anywhere;
}}

.st-key-overview_trend_customer_performance .insight-customer-performance
    tr:last-child :is(th, td) {{
    border-bottom: 0;
}}

/* Native widget surfaces */
[data-testid="stApp"] [data-baseweb="select"] > div,
[data-testid="stApp"] [data-baseweb="input"],
[data-testid="stApp"] [data-baseweb="textarea"],
[data-testid="stFileUploaderDropzone"] {{
    background-color: var(--insight-surface);
    color: var(--insight-text);
    border-color: var(--insight-border);
    border-radius: 10px;
}}

[data-testid="stApp"] [data-baseweb="input"] input,
[data-testid="stApp"] [data-baseweb="textarea"] textarea,
[data-testid="stApp"] [data-baseweb="select"] input {{
    background-color: transparent;
    color: var(--insight-text);
    font-family: var(--insight-font);
}}

[data-testid="stApp"] [data-baseweb="select"] > div > div,
[data-testid="stApp"] [data-baseweb="select"] [role="combobox"],
[data-testid="stApp"] [data-baseweb="select"] svg {{
    color: var(--insight-text);
}}

/* Override native BaseWeb fills that otherwise retain Streamlit's theme. */
[data-testid="stApp"] :is([data-testid="stSelectbox"],
    [data-testid="stMultiSelect"]) [data-baseweb="select"],
[data-testid="stApp"] :is([data-testid="stSelectbox"],
    [data-testid="stMultiSelect"]) [data-baseweb="select"] > div {{
    background-color: var(--insight-surface) !important;
    border-color: var(--insight-border) !important;
    color: var(--insight-text) !important;
}}

[data-testid="stApp"] :is([data-testid="stSelectbox"],
    [data-testid="stMultiSelect"]) [data-baseweb="select"] > div > div,
[data-testid="stApp"] :is([data-testid="stSelectbox"],
    [data-testid="stMultiSelect"]) [data-baseweb="select"] svg {{
    background-color: transparent !important;
    color: var(--insight-text) !important;
}}

[data-testid="stApp"] [data-baseweb="select"]:focus-within > div,
[data-testid="stApp"] [data-baseweb="input"]:focus-within {{
    border-color: var(--insight-accent) !important;
    box-shadow: 0 0 0 1px var(--insight-accent);
}}

[data-testid="stApp"] [data-baseweb="input"],
[data-testid="stApp"] [data-baseweb="textarea"] {{
    background-color: var(--insight-surface) !important;
    color: var(--insight-text) !important;
}}

[data-testid="stApp"] :is(input, textarea)::placeholder {{
    color: var(--insight-muted);
    opacity: 1;
}}

[data-testid="stNumberInput"] button {{
    background-color: var(--insight-surface);
    color: var(--insight-text);
}}

[data-testid="stFileUploaderDropzoneInstructions"] :is(span, small) {{
    color: var(--insight-muted);
}}

[data-testid="stFileUploaderFile"] {{
    background-color: var(--insight-nav-background) !important;
    color: var(--insight-nav-text) !important;
    border-radius: 10px;
}}

[data-testid="stFileUploaderFile"] :is(p, span, small, svg, button) {{
    color: var(--insight-nav-text) !important;
}}

[data-testid="stFileUploaderFileData"] {{
    color: var(--insight-nav-text) !important;
}}

[data-testid="stFileUploader"] button {{
    color: var(--insight-text);
}}

/* Select menu may be rendered outside the main application block. */
[data-baseweb="popover"] [role="listbox"],
[data-baseweb="popover"] [role="option"] {{
    background-color: var(--insight-surface) !important;
    color: var(--insight-text) !important;
}}

[data-baseweb="popover"] [role="option"]:is(:hover, [aria-selected="true"]) {{
    background-color: var(--insight-nav-background) !important;
    color: var(--insight-nav-text) !important;
}}

/* Secondary and primary actions */
:is([data-testid="stBaseButton-secondary"],
    [data-testid="stBaseButton-secondaryFormSubmit"],
    button[kind="secondary"], button[kind="secondaryFormSubmit"]) {{
    background-color: var(--insight-surface);
    color: var(--insight-text);
    border: 1px solid var(--insight-border);
    border-radius: 10px;
}}

:is([data-testid="stBaseButton-primary"],
    [data-testid="stBaseButton-primaryFormSubmit"],
    button[kind="primary"], button[kind="primaryFormSubmit"]) {{
    background-color: var(--insight-primary-background);
    color: var(--insight-primary-text);
    border: 1px solid var(--insight-primary-background);
    border-radius: 10px;
    font-weight: 600;
}}

:is([data-testid="stBaseButton-primary"],
    [data-testid="stBaseButton-primaryFormSubmit"],
    button[kind="primary"], button[kind="primaryFormSubmit"]):not(:disabled):hover {{
    background-color: var(--insight-primary-background);
    color: var(--insight-primary-text);
    border-color: var(--insight-accent);
}}

[data-testid="stApp"] :is(
    [data-testid="stBaseButton-primary"],
    [data-testid="stBaseButton-primaryFormSubmit"],
    button[kind="primary"], button[kind="primaryFormSubmit"]
) p {{
    color: var(--insight-primary-text);
}}

/* The standalone query panel uses the same neutral card surface. */
.st-key-query_builder_panel {{
    background-color: var(--insight-surface);
    border-color: var(--insight-border);
    border-radius: 14px;
}}

/* Reserve the whole header in flow: metadata must never sit under a KPI. */
.st-key-page_heading,
.st-key-page_heading > [data-testid="stVerticalBlock"] {{
    box-sizing: border-box;
    gap: 0.2rem !important;
    min-height: 3.7rem;
    height: auto !important;
    flex-shrink: 0 !important;
    overflow: visible !important;
}}

[data-testid="stApp"] .st-key-page_heading h1 {{
    font-size: clamp(1.4rem, 2vw, 1.75rem);
    line-height: 1.25;
    margin: 0 !important;
    padding: 0 !important;
}}

.st-key-page_heading :is([data-testid="stElementContainer"],
    .element-container):has(h1),
.st-key-page_header_title :is(
    [data-testid="stHeading"], [data-testid="stHeadingWithActionElements"]
) {{
    min-height: 2.2rem;
    height: auto !important;
    flex-shrink: 0;
    overflow: visible !important;
}}

.st-key-page_header_metadata,
.st-key-page_header_metadata > [data-testid="stHorizontalBlock"] {{
    gap: 0.15rem 0.8rem !important;
    flex-wrap: wrap;
    align-items: center;
    min-height: 1.35rem;
    height: auto !important;
    flex-shrink: 0 !important;
    overflow: visible !important;
}}

/* Size the native element wrappers as well as the visible caption text. */
:is(.st-key-page_header_caption, .st-key-page_header_status),
:is(.st-key-page_header_caption, .st-key-page_header_status) :is(
    [data-testid="stElementContainer"], .element-container,
    [data-testid="stMarkdownContainer"], [data-testid="stCaptionContainer"]
) {{
    box-sizing: border-box;
    min-height: 1.1rem;
    height: auto !important;
    flex-shrink: 0 !important;
    overflow: visible !important;
}}

[data-testid="stApp"] :is(.st-key-page_header_caption, .st-key-page_header_status)
    :is([data-testid="stMarkdownContainer"], [data-testid="stCaptionContainer"]) p {{
    color: var(--insight-muted);
    font-size: 0.78rem;
    line-height: 1.35;
    margin: 0 !important;
    padding: 0 !important;
}}

/* No empty status row before analysis or after an invalidated upload. */
.st-key-page_header_status:has([data-testid="stEmpty"]) {{
    display: none;
}}

[data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"],
[data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlockBorderWrapper"]
    > [data-testid="stVerticalBlock"] {{
    gap: 0.6rem !important;
}}

/* Compact toolbar aligned with Streamlit’s native top-right menu. */
.st-key-page_header_row {{
    align-items: flex-start;
    overflow: visible;
}}

.st-key-header_toolbar {{
    box-sizing: border-box;
    background-color: var(--insight-surface);
    border: 1px solid var(--insight-border);
    border-radius: 8px;
    padding: 0.15rem 0.2rem;
    max-width: 100%;
    overflow: visible;
}}

.st-key-header_toolbar,
.st-key-header_toolbar > [data-testid="stHorizontalBlock"] {{
    gap: 0.25rem !important;
    align-items: center;
}}

.st-key-header_toolbar :is(.st-key-theme_control_light,
    .st-key-theme_control_dark) button {{
    position: relative;
    min-height: 1.75rem !important;
    height: 1.75rem;
    min-width: 0;
    padding: 0.1rem;
    justify-content: center;
    gap: 0;
    border-radius: 6px;
}}

/* Keep the localized button labels available to assistive technology. */
.st-key-header_toolbar :is(.st-key-theme_control_light,
    .st-key-theme_control_dark) button [data-testid="stMarkdownContainer"] {{
    position: absolute !important;
    width: 1px;
    height: 1px;
    overflow: hidden;
    clip-path: inset(50%);
    white-space: nowrap;
}}

[data-testid="stApp"] .st-key-header_toolbar
    :is(.st-key-theme_control_light, .st-key-theme_control_dark)
    :is([data-testid="stBaseButton-primary"], button[kind="primary"]) {{
    background-color: var(--insight-nav-background);
    border-color: var(--insight-accent);
    color: var(--insight-nav-text);
}}

.st-key-header_toolbar :is([data-testid="stPopoverButton"],
    [data-testid="stPopover"] > button) {{
    background: var(--insight-surface) !important;
    color: var(--insight-text) !important;
    border: 1px solid var(--insight-border);
    border-radius: 8px;
    font-size: 0.75rem;
    min-height: 1.75rem !important;
    height: 1.75rem;
    padding: 0.1rem 0.35rem;
}}

.st-key-header_toolbar :is([data-testid="stPopoverButton"],
    [data-testid="stPopover"] > button) p {{
    color: var(--insight-text) !important;
    font-size: 0.75rem;
    font-weight: 600;
}}

/* Keep both header popover panels readable in light and dark themes. */
[data-testid="stPopoverBody"] {{
    background-color: var(--insight-surface) !important;
    color: var(--insight-text) !important;
    border-color: var(--insight-border) !important;
}}

[data-testid="stPopoverBody"] [data-testid="stRadio"] label p {{
    color: var(--insight-text) !important;
}}

/* The native header is 3.75rem tall; center the toolbar at 1.875rem.
   Reserve the rightmost space for Streamlit's own three-dot menu. */
@media (min-width: 769px) {{
    [data-testid="stMainBlockContainer"] {{
        padding-top: 3.85rem;
    }}

    .st-key-header_toolbar {{
        position: fixed !important;
        top: 1.875rem;
        right: 3.25rem;
        transform: translateY(-50%);
        width: max-content !important;
        max-width: calc(100vw - 6.5rem);
        margin: 0 !important;
        z-index: 1000001;
    }}
}}

/* On wide desktops, use the left side of the native header band rather
   than leaving its full height empty above the page title. The title and
   status stay in document flow; only their paint layer is raised above
   Streamlit's opaque header. The right-side controls keep their own layer. */
@media (min-width: 1150px) {{
    [data-testid="stMainBlockContainer"] {{
        padding-top: 0.75rem !important;
    }}

    .st-key-page_header_title,
    .st-key-page_header_metadata {{
        position: relative;
        z-index: 1000001;
        pointer-events: none;
    }}

    /* The native title container is content-sized, not page-width-sized.
       Do not subtract toolbar width from that intrinsically sized parent. */
    .st-key-page_header_title {{
        width: max-content !important;
        min-width: max-content !important;
        max-width: none !important;
        flex: 0 0 auto !important;
    }}

    .st-key-page_header_title [data-testid="stElementContainer"] {{
        width: max-content !important;
        min-width: max-content !important;
        max-width: none !important;
    }}

    [data-testid="stApp"] .st-key-page_header_title h1 {{
        white-space: nowrap !important;
        overflow-wrap: normal !important;
        word-break: normal !important;
    }}
}}

/* Give the sidebar room at the top without increasing the width. */
[data-testid="stSidebar"] [data-testid="stSidebarHeader"] {{
    height: 2.25rem !important;
    min-height: 2.25rem !important;
    margin-bottom: 0.35rem !important;
}}

[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {{
    padding-top: 0.35rem !important;
}}

.st-key-sidebar_shell,
.st-key-sidebar_shell > [data-testid="stVerticalBlock"] {{
    gap: 0.85rem !important;
}}

.st-key-sidebar_brand,
.st-key-sidebar_brand > [data-testid="stVerticalBlock"] {{
    gap: 0.55rem !important;
}}

[data-testid="stApp"] .st-key-sidebar_brand h1 {{
    font-size: 1.45rem;
    line-height: 1.3;
    margin: 0;
    padding: 0 0 0.35rem;
}}

.st-key-sidebar_brand :is([data-testid="stElementContainer"],
    .element-container):has(h1) {{
    min-height: 2.15rem;
    height: auto !important;
    flex-shrink: 0;
}}

[data-testid="stApp"] .st-key-sidebar_brand [data-testid="stMarkdownContainer"] p {{
    color: var(--insight-muted);
    font-size: 0.8rem;
    margin: 0 !important;
    line-height: 1.45;
    padding: 0.1rem 0 0.3rem;
}}

.st-key-dashboard_navigation,
.st-key-dashboard_navigation > [data-testid="stVerticalBlock"] {{
    gap: 0.8rem !important;
}}

.st-key-dashboard_navigation [class*="st-key-navigation_group_"],
.st-key-dashboard_navigation [class*="st-key-navigation_group_"] >
    [data-testid="stVerticalBlock"] {{
    gap: 0.35rem !important;
}}

/* Reserve a separate, in-flow row for each navigation section heading. */
.st-key-dashboard_navigation [class*="st-key-navigation_heading_"] {{
    box-sizing: border-box;
    min-height: 1.65rem;
    height: auto !important;
    flex-shrink: 0;
    padding: 0.2rem 0 0.3rem;
}}

.st-key-dashboard_navigation [class*="st-key-navigation_heading_"] :is(
    [data-testid="stElementContainer"], .element-container
) {{
    min-height: 1.15rem;
    height: auto !important;
    flex-shrink: 0;
}}

[data-testid="stApp"] .st-key-dashboard_navigation
    [class*="st-key-navigation_heading_"] [data-testid="stMarkdownContainer"] p {{
    color: var(--insight-muted);
    text-transform: uppercase;
    font-size: 0.73rem;
    font-weight: 650;
    letter-spacing: 0.04em;
    line-height: 1.45;
    margin: 0 !important;
    padding: 0 !important;
}}

/* Left-align both the button and Streamlit's inner label/icon wrapper. */
[data-testid="stApp"] :is(
    .st-key-dashboard_navigation, .st-key-navigation_assistant
) button {{
    width: 100%;
    display: flex !important;
    align-items: center !important;
    justify-content: flex-start !important;
    text-align: left !important;
    gap: 0.5rem;
    min-height: 2.05rem;
    height: auto;
    border: 1px solid transparent;
    border-radius: 8px;
    padding: 0.28rem 0.58rem;
    background-color: transparent;
    color: var(--insight-text);
}}

[data-testid="stApp"] :is(
    .st-key-dashboard_navigation, .st-key-navigation_assistant
) button :is(div, [data-testid="stMarkdownContainer"]) {{
    justify-content: flex-start !important;
    justify-items: start !important;
    text-align: left !important;
    min-width: 0;
    margin-inline: 0 !important;
}}

[data-testid="stApp"] :is(
    .st-key-dashboard_navigation, .st-key-navigation_assistant
) button > :is(
    [data-testid="stMarkdownContainer"],
    div:has([data-testid="stMarkdownContainer"]),
    span:has([data-testid="stMarkdownContainer"])
) {{
    flex: 1 1 auto;
    min-width: 0;
}}

[data-testid="stApp"] :is(
    .st-key-dashboard_navigation, .st-key-navigation_assistant
) button :is([data-testid="stIconMaterial"], svg) {{
    flex: 0 0 auto;
}}

[data-testid="stApp"] .st-key-dashboard_navigation button p,
[data-testid="stApp"] .st-key-navigation_assistant button p {{
    color: inherit !important;
    margin: 0 !important;
    text-align: left !important;
    white-space: normal;
    overflow-wrap: anywhere;
    font-size: 0.85rem;
    line-height: 1.35;
}}

[data-testid="stApp"] .st-key-dashboard_navigation button:not(:disabled):hover,
[data-testid="stApp"] .st-key-dashboard_navigation :is(
    [data-testid="stBaseButton-primary"], button[kind="primary"]
) {{
    background-color: var(--insight-nav-background);
    color: var(--insight-nav-text);
    border-color: var(--insight-nav-background);
}}

[data-testid="stApp"] .st-key-dashboard_navigation button:disabled {{
    background-color: transparent;
    color: var(--insight-muted);
    opacity: 0.62;
    cursor: not-allowed;
}}

[data-testid="stApp"] .st-key-navigation_assistant button {{
    background-color: var(--insight-assistant-background);
    border: 1px solid var(--insight-assistant-background);
    color: var(--insight-assistant-text);
    border-radius: 10px;
    opacity: 0.8;
    cursor: not-allowed;
}}

[data-testid="stApp"] .st-key-navigation_assistant button p {{
    color: var(--insight-assistant-text) !important;
}}

/* The dataset popover takes one row in the sidebar, even when opened. */
[data-testid="stSidebar"] .st-key-sidebar_dataset,
[data-testid="stSidebar"] .st-key-sidebar_dataset > [data-testid="stVerticalBlock"] {{
    gap: 0.2rem !important;
}}

[data-testid="stSidebar"] .st-key-sidebar_dataset :is(
    [data-testid="stPopoverButton"], [data-testid="stPopover"] > button
) {{
    width: 100%;
    background: var(--insight-surface) !important;
    color: var(--insight-text) !important;
    border: 1px solid var(--insight-border);
    border-radius: 8px;
    min-height: 1.95rem !important;
    height: auto !important;
    padding: 0.2rem 0.5rem !important;
    justify-content: space-between;
}}

[data-testid="stSidebar"] .st-key-sidebar_dataset :is(
    [data-testid="stPopoverButton"], [data-testid="stPopover"] > button
) p {{
    color: var(--insight-text) !important;
    font-size: 0.8rem;
    font-weight: 600;
    line-height: 1.3;
    white-space: normal;
    overflow-wrap: anywhere;
}}

/* Reserve the filename's own line before the navigation group starts. */
[data-testid="stSidebar"] .st-key-sidebar_dataset :is(
    [data-testid="stElementContainer"], .element-container
):has([data-testid="stCaptionContainer"]),
[data-testid="stSidebar"] .st-key-sidebar_dataset [data-testid="stCaptionContainer"] {{
    min-height: 1.1rem;
    height: auto !important;
    flex-shrink: 0 !important;
    overflow: visible !important;
}}

[data-testid="stSidebar"] .st-key-sidebar_dataset:has([data-testid="stCaptionContainer"]) {{
    padding-bottom: 0.2rem;
}}

[data-testid="stSidebar"] .st-key-sidebar_dataset [data-testid="stCaptionContainer"] p {{
    font-size: 0.72rem;
    line-height: 1.3;
    margin: 0 !important;
    overflow-wrap: anywhere;
}}

.st-key-dataset_popup_content,
.st-key-dataset_popup_content > [data-testid="stVerticalBlock"] {{
    gap: 0.45rem !important;
}}

.st-key-dataset_popup_content [data-testid="stFileUploaderDropzone"] {{
    background-color: var(--insight-surface) !important;
    border-color: var(--insight-border) !important;
    padding: 0.45rem !important;
    min-height: 0;
    height: auto !important;
}}

.st-key-dataset_popup_content [data-testid="stWidgetLabel"] p {{
    font-size: 0.8rem;
}}

.st-key-dataset_popup_content :is(
    [data-testid="stBaseButton-primary"], button[kind="primary"]
) {{
    background-color: var(--insight-primary-background) !important;
    color: var(--insight-primary-text) !important;
    border-color: var(--insight-primary-background) !important;
    min-height: 2rem !important;
}}

.st-key-dataset_popup_content :is(
    [data-testid="stBaseButton-primary"], button[kind="primary"]
) p {{
    color: var(--insight-primary-text) !important;
}}

/* Preserve the native sidebar-collapse control without dedicating a full
   empty row to it. The brand has its own reserved right-hand icon space. */
@media (min-width: 769px) {{
    [data-testid="stSidebar"] [data-testid="stSidebarContent"] {{
        position: relative;
    }}

    [data-testid="stSidebar"] [data-testid="stSidebarHeader"] {{
        position: absolute !important;
        top: 0.45rem;
        right: 0.55rem;
        left: auto;
        width: auto !important;
        margin: 0 !important;
        padding: 0 !important;
        z-index: 3;
    }}

    [data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {{
        padding-top: 0.8rem !important;
    }}

    .st-key-sidebar_shell,
    .st-key-sidebar_shell > [data-testid="stVerticalBlock"] {{
        gap: 0.55rem !important;
    }}

    .st-key-sidebar_brand,
    .st-key-sidebar_brand > [data-testid="stVerticalBlock"] {{
        gap: 0.2rem !important;
        min-height: 3.4rem;
        height: auto !important;
        flex-shrink: 0 !important;
    }}

    .st-key-sidebar_brand :is(
        [data-testid="stElementContainer"], .element-container
    ):has([data-testid="stMarkdownContainer"] p),
    .st-key-sidebar_brand [data-testid="stMarkdownContainer"]:has(p) {{
        min-height: 1.2rem;
        height: auto !important;
        flex-shrink: 0 !important;
        overflow: visible !important;
    }}

    [data-testid="stApp"] .st-key-sidebar_brand h1 {{
        font-size: 1.35rem;
        padding: 0 2rem 0 0;
    }}

    .st-key-sidebar_brand :is([data-testid="stElementContainer"],
        .element-container):has(h1) {{
        overflow: visible !important;
    }}

    [data-testid="stApp"] .st-key-sidebar_brand [data-testid="stMarkdownContainer"] p {{
        font-size: 0.74rem;
        line-height: 1.3;
        padding: 0;
    }}
}}

/* Dataset and API status remain accessible in compact disclosure panels. */
[data-testid="stSidebar"] :is(
    .st-key-sidebar_dataset, .st-key-sidebar_preferences
) [data-testid="stExpander"] details {{
    border: 1px solid var(--insight-border);
    border-radius: 10px;
}}

[data-testid="stSidebar"] :is(
    .st-key-sidebar_dataset, .st-key-sidebar_preferences
) [data-testid="stExpander"] summary {{
    font-size: 0.86rem;
    font-weight: 600;
    min-height: 2.3rem;
    padding: 0.4rem 0.65rem;
}}

[data-testid="stApp"] :is(button, input, textarea,
    [role="combobox"]):focus-visible {{
    outline: 2px solid var(--insight-accent);
    outline-offset: 2px;
}}

@media (max-width: 768px) {{
    [data-testid="stMainBlockContainer"] {{
        padding-inline: 1rem;
        padding-bottom: 1.5rem;
    }}
}}
{_build_kpi_palette_overrides(theme)}{_build_light_surface_styles(theme)}</style>"""
