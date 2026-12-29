"""Build the dashboard's theme-dependent presentation stylesheet."""

from frontend.theme import DashboardTheme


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
    padding: 0.65rem 0.8rem;
    min-height: 5.5rem;
    min-width: 0;
    border-radius: 14px;
    gap: 0.25rem !important;
}}

[data-testid="stApp"] :is(.st-key-sales_kpis, .st-key-overview_secondary_kpis)
    [data-testid="stMetricLabel"] {{
    min-height: 2.3em;
    height: auto;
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

/* Allocate space at the element level, not with collapsed text margins. */
.st-key-page_heading,
.st-key-page_heading > [data-testid="stVerticalBlock"] {{
    gap: 0.7rem !important;
}}

[data-testid="stApp"] .st-key-page_heading h1 {{
    font-size: clamp(1.65rem, 2.4vw, 2.2rem);
    line-height: 1.25;
    margin: 0;
    padding: 0 0 0.35rem;
}}

.st-key-page_heading :is([data-testid="stElementContainer"],
    .element-container):has(h1) {{
    min-height: 3.1rem;
    height: auto !important;
    flex-shrink: 0;
}}

[data-testid="stApp"] .st-key-page_header_caption [data-testid="stMarkdownContainer"] p {{
    color: var(--insight-muted);
    line-height: 1.45;
    margin: 0 !important;
    padding: 0.1rem 0 0.2rem;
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
</style>"""
