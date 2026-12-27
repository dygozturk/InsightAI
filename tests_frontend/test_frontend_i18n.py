"""Tests for InsightAI internationalization utilities."""

import json
from string import Formatter

import pytest

from frontend import i18n


@pytest.mark.parametrize(
    "language",
    ["en", "tr", "de", "it", "fr"],
)
def test_normalize_supported_language(language):
    assert i18n.normalize_language(language) == language


@pytest.mark.parametrize(
    "language",
    [None, "", "es", "EN"],
)
def test_normalize_unsupported_language(language):
    assert i18n.normalize_language(language) == "en"


@pytest.mark.parametrize(
    "language, expected",
    [
        ("en", "File is empty."),
        ("tr", "Dosya boş."),
        ("de", "Die Datei ist leer."),
        ("it", "Il file è vuoto."),
        ("fr", "Le fichier est vide."),
    ],
)
def test_translate_supported_languages(language, expected):
    assert i18n.translate(
        "error.empty_file",
        language=language,
    ) == expected


def test_translate_default_language():
    assert i18n.translate(
        "sidebar.language"
    ) == "Language"


@pytest.mark.parametrize(
    "language, expected",
    [
        ("en", "Analytics engine: DuckDB"),
        ("tr", "Analiz motoru: DuckDB"),
    ],
)
def test_translate_with_format_values(language, expected):
    result = i18n.translate(
        "analysis.engine",
        language=language,
        engine="DuckDB",
    )

    assert result == expected


def test_missing_translation_falls_back_to_english(
    monkeypatch,
):
    catalogs = {
        "en": {
            "test.message": "Hello {name}",
        },
        "tr": {},
    }

    monkeypatch.setattr(
        i18n,
        "_load_catalog",
        catalogs.__getitem__,
    )

    result = i18n.translate(
        "test.message",
        language="tr",
        name="Duygu",
    )

    assert result == "Hello Duygu"


def test_unknown_translation_returns_key():
    key = "test.nonexistent_translation"

    assert i18n.translate(
        key,
        language="tr",
    ) == key


def get_placeholders(message):
    return {
        field_name
        for _, field_name, _, _ in Formatter().parse(message)
        if field_name is not None
    }


@pytest.mark.parametrize(
    "language",
    ["en", "tr", "de", "it", "fr"],
)
def test_translation_catalog_consistency(language):
    default_catalog = json.loads(
        (i18n.LOCALES_DIR / "en.json").read_text(
            encoding="utf-8"
        )
    )

    catalog = json.loads(
        (i18n.LOCALES_DIR / f"{language}.json").read_text(
            encoding="utf-8"
        )
    )

    assert default_catalog
    assert set(catalog) == set(default_catalog)

    for key, message in catalog.items():
        assert isinstance(message, str)
        assert message.strip()

        assert get_placeholders(message) == (
            get_placeholders(default_catalog[key])
        )
