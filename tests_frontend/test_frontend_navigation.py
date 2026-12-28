"""Tests for the InsightAI navigation catalogue and page state."""

from dataclasses import FrozenInstanceError
import json
from pathlib import Path

import pytest

from frontend.i18n import translate
from frontend.navigation import (
    ALL_PAGES,
    ASSISTANT_PAGE,
    AVAILABLE_PAGE_IDS,
    DEFAULT_PAGE,
    NAVIGATION_SECTIONS,
    normalize_page,
)


def test_navigation_sections_have_expected_order():
    assert [section.label_key for section in NAVIGATION_SECTIONS] == [
        "nav.section.general",
        "nav.section.analytics",
        "nav.section.advanced",
        "nav.section.workspace",
    ]

    assert [page.page_id for page in ALL_PAGES] == [
        "overview",
        "sales",
        "products",
        "customers",
        "geography",
        "cancellations",
        "basket",
        "forecast",
        "query",
        "quality",
        "data_source",
        "settings",
        "assistant",
    ]


def test_navigation_pages_use_unique_ids_and_labels():
    page_ids = [page.page_id for page in ALL_PAGES]
    labels = [page.label_key for page in ALL_PAGES]

    assert len(page_ids) == len(set(page_ids))
    assert len(labels) == len(set(labels))
    assert all(
        page.icon.startswith(":material/") and page.icon.endswith(":")
        for page in ALL_PAGES
    )


def test_initial_availability_matches_existing_analysis_features():
    assert DEFAULT_PAGE == "overview"

    assert AVAILABLE_PAGE_IDS == (
        "overview",
        "sales",
        "products",
        "customers",
        "query",
        "quality",
    )

    assert not ASSISTANT_PAGE.available


@pytest.mark.parametrize("page_id", AVAILABLE_PAGE_IDS)
def test_normalize_page_preserves_available_destination(page_id):
    assert normalize_page(page_id) == page_id


@pytest.mark.parametrize(
    "page_id",
    [
        None,
        "",
        " unknown ",
        "geography",
        "cancellations",
        "basket",
        "forecast",
        "data_source",
        "settings",
        "assistant",
    ],
)
def test_normalize_page_falls_back_for_unavailable_destinations(page_id):
    assert normalize_page(page_id) == DEFAULT_PAGE


def test_navigation_definitions_are_immutable():
    with pytest.raises(FrozenInstanceError):
        ALL_PAGES[0].available = False

    with pytest.raises(FrozenInstanceError):
        NAVIGATION_SECTIONS[0].pages = ()

@pytest.mark.parametrize("language", ["en", "tr", "de", "fr", "it"])
def test_every_navigation_label_exists_in_each_locale(language):
    locale_path = (
        Path(__file__).resolve().parents[1]
        / "frontend" / "locales" / f"{language}.json"
    )
    catalog = json.loads(locale_path.read_text(encoding="utf-8"))

    keys = (
        [section.label_key for section in NAVIGATION_SECTIONS]
        + [page.label_key for page in ALL_PAGES]
        + ["nav.coming_soon"]
    )

    for key in keys:
        assert key in catalog
        assert catalog[key].strip()
        assert translate(key, language) == catalog[key]
