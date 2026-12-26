"""Internationalization utilities for InsightAI."""

import json

from functools import lru_cache
from pathlib import Path


DEFAULT_LANGUAGE = "en"

LANGUAGE_LABELS = {
    "en": "English",
    "tr": "Türkçe",
    "de": "Deutsch",
    "it": "Italiano",
    "fr": "Français",
}

LOCALES_DIR = Path(__file__).resolve().parent / "locales"


def normalize_language(
    language: str | None,
) -> str:
    """Return a supported language or the default language."""

    if language is not None and language in LANGUAGE_LABELS:
        return language

    return DEFAULT_LANGUAGE


@lru_cache(maxsize=len(LANGUAGE_LABELS))
def _load_catalog(
    language: str,
) -> dict[str, str]:
    """Load and cache a translation catalog."""

    catalog_path = LOCALES_DIR / f"{language}.json"

    with catalog_path.open(encoding="utf-8") as file:
        return json.load(file)


def translate(
    key: str,
    language: str = DEFAULT_LANGUAGE,
    **values: object,
) -> str:
    """Translate a message with English fallback."""

    selected_language = normalize_language(language)

    catalog = _load_catalog(selected_language)

    message = catalog.get(key)

    if message is None:
        default_catalog = _load_catalog(DEFAULT_LANGUAGE)

        message = default_catalog.get(key)

    if message is None:
        return key

    return message.format(**values)
