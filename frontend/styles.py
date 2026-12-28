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

/* Existing tab navigation */
[data-testid="stTabs"] [role="tab"] {{
    color: var(--insight-muted);
    font-family: var(--insight-font);
}}

[data-testid="stTabs"] [role="tab"][aria-selected="true"] {{
    background-color: var(--insight-nav-background);
    color: var(--insight-nav-text);
    border-radius: 8px 8px 0 0;
}}

[data-testid="stTabs"] [role="tab"][aria-selected="true"] p {{
    color: var(--insight-nav-text);
}}

[data-testid="stTabs"] [data-baseweb="tab-highlight"],
[data-baseweb="tab-highlight"] {{
    background-color: var(--insight-accent) !important;
}}

[data-testid="stApp"] :is(button, input, textarea,
    [role="combobox"], [role="tab"]):focus-visible {{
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
