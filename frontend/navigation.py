"""Stable navigation definitions for the InsightAI dashboard."""

from dataclasses import dataclass


DEFAULT_PAGE = "overview"


@dataclass(frozen=True, slots=True)
class NavigationPage:
    """A dashboard destination and its initial availability."""

    page_id: str
    label_key: str
    icon: str
    available: bool = True


@dataclass(frozen=True, slots=True)
class NavigationSection:
    """An ordered group of related dashboard destinations."""

    label_key: str
    pages: tuple[NavigationPage, ...]


NAVIGATION_SECTIONS = (
    NavigationSection(
        "nav.section.general",
        (
            NavigationPage(
                "overview", "nav.overview", ":material/dashboard:"
            ),
        ),
    ),
    NavigationSection(
        "nav.section.analytics",
        (
            NavigationPage(
                "sales", "nav.sales", ":material/monitoring:"
            ),
            NavigationPage(
                "products", "nav.products", ":material/inventory_2:"
            ),
            NavigationPage(
                "customers", "nav.customers", ":material/group:"
            ),
            NavigationPage(
                "geography", "nav.geography", ":material/public:",
                available=False,
            ),
            NavigationPage(
                "cancellations", "nav.cancellations",
                ":material/assignment_return:",
                available=False,
            ),
        ),
    ),
    NavigationSection(
        "nav.section.advanced",
        (
            NavigationPage(
                "basket", "nav.basket", ":material/shopping_cart:",
                available=False,
            ),
            NavigationPage(
                "forecast", "nav.forecast", ":material/query_stats:",
                available=False,
            ),
            NavigationPage(
                "query", "nav.query", ":material/search:"
            ),
        ),
    ),
    NavigationSection(
        "nav.section.workspace",
        (
            NavigationPage(
                "quality", "nav.quality", ":material/verified_user:"
            ),
            NavigationPage(
                "data_source", "nav.data_source", ":material/database:",
                available=False,
            ),
            NavigationPage(
                "settings", "nav.settings", ":material/settings:",
                available=False,
            ),
        ),
    ),
)

# The future assistant is a dedicated action, not a working analysis page.
ASSISTANT_PAGE = NavigationPage(
    "assistant", "nav.assistant", ":material/auto_awesome:",
    available=False,
)

ALL_PAGES = tuple(
    page
    for section in NAVIGATION_SECTIONS
    for page in section.pages
) + (ASSISTANT_PAGE,)

AVAILABLE_PAGE_IDS = tuple(
    page.page_id
    for page in ALL_PAGES
    if page.available
)


def normalize_page(page_id: str | None) -> str:
    """Return an available page or the default overview destination."""

    if page_id is not None and page_id in AVAILABLE_PAGE_IDS:
        return page_id

    return DEFAULT_PAGE
