"""Formatting helpers for the InsightAI dashboard."""

import math

from frontend.i18n import (
    DEFAULT_LANGUAGE,
    normalize_language,
)


MISSING_VALUE = "\u2014"


NUMBER_SEPARATORS = {
    "en": (".", ","),
    "tr": (",", "."),
    "de": (",", "."),
    "it": (",", "."),
    "fr": (",", "\u202f"),
}


PERCENT_PATTERNS = {
    "en": "{value}%",
    "tr": "%{value}",
    "de": "{value}\u00a0%",
    "it": "{value}%",
    "fr": "{value}\u00a0%",
}

DATE_FORMATS = {
    "en": "%Y-%m-%d",
    "tr": "%d.%m.%Y",
    "de": "%d.%m.%Y",
    "it": "%d/%m/%Y",
    "fr": "%d/%m/%Y",
}

def get_number_separators(
    language: str = DEFAULT_LANGUAGE,
) -> tuple[str, str]:
    """Return decimal and thousands separators."""

    return NUMBER_SEPARATORS[
        normalize_language(language)
    ]

def get_date_format(
    language: str = DEFAULT_LANGUAGE,
) -> str:
    """Return a locale-specific date format."""

    return DATE_FORMATS[
        normalize_language(language)
    ]

def format_number(
    value: object,
    decimal_places: int = 0,
    language: str = DEFAULT_LANGUAGE,
) -> str:
    """Format a numeric value using locale-specific separators."""

    if isinstance(value, bool):
        return MISSING_VALUE

    if not isinstance(value, (int, float)):
        return MISSING_VALUE

    if isinstance(value, float) and not math.isfinite(value):
        return MISSING_VALUE

    if isinstance(value, int) and decimal_places == 0:
        formatted = f"{value:,}"

    else:
        formatted = f"{value:,.{decimal_places}f}"

    decimal_separator, thousands_separator = (
        get_number_separators(language)
    )

    return formatted.translate(
        str.maketrans(
            {
                ".": decimal_separator,
                ",": thousands_separator,
            }
        )
    )


def format_percentage(
    value: object,
    decimal_places: int = 2,
    language: str = DEFAULT_LANGUAGE,
) -> str:
    """Format a percentage value using locale-specific rules."""

    formatted = format_number(
        value,
        decimal_places,
        language=language,
    )

    if formatted == MISSING_VALUE:
        return MISSING_VALUE

    pattern = PERCENT_PATTERNS[
        normalize_language(language)
    ]

    return pattern.format(value=formatted)
