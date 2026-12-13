import pytest

import i18n


def test_supported_languages():
    assert i18n.LANGUAGES == ("fr", "en", "ar")
    assert i18n.DEFAULT_LANGUAGE == "fr"
    assert set(i18n.LANGUAGE_NAMES) == set(i18n.LANGUAGES)
    assert set(i18n.RTL_LANGUAGES) == {"ar"}


def test_all_languages_share_the_same_keys():
    reference = set(i18n.TRANSLATIONS[i18n.DEFAULT_LANGUAGE])
    assert reference, "aucune clé de traduction"
    for language in i18n.LANGUAGES:
        assert set(i18n.TRANSLATIONS[language]) == reference, f"clés différentes pour {language}"


@pytest.mark.parametrize("language", i18n.LANGUAGES)
def test_no_empty_translation(language):
    for key, value in i18n.TRANSLATIONS[language].items():
        assert value.strip(), f"{language}/{key} est vide"
        assert value == value.strip(), f"{language}/{key} contient des espaces parasites"


def test_placeholders_are_consistent_across_languages():
    for key, value in i18n.TRANSLATIONS[i18n.DEFAULT_LANGUAGE].items():
        expected = value.count("{limit}")
        for language in i18n.LANGUAGES:
            assert i18n.TRANSLATIONS[language][key].count("{limit}") == expected, f"{language}/{key}"


@pytest.mark.parametrize(
    ("code", "expected"),
    [
        ("fr", "fr"),
        ("FR", "fr"),
        ("fr_FR", "fr"),
        ("fr-CA", "fr"),
        ("en_GB", "en"),
        ("ar_EG", "ar"),
        ("ar", "ar"),
        ("de_DE", "fr"),
        ("", "fr"),
        (None, "fr"),
    ],
)
def test_normalize_language(code, expected):
    assert i18n.normalize_language(code) == expected
    assert i18n.language_from_locale(code) == expected


def test_is_rtl():
    assert i18n.is_rtl("ar") is True
    assert i18n.is_rtl("ar_MA") is True
    assert i18n.is_rtl("fr") is False
    assert i18n.is_rtl("en") is False
    assert i18n.is_rtl("inconnu") is False


def test_translate_returns_requested_language():
    assert i18n.translate("fr", "action_start") == "Démarrer"
    assert i18n.translate("en", "action_start") == "Start"
    assert i18n.translate("ar", "action_start") == "بدء"


def test_translate_formats_placeholders():
    text = i18n.translate("fr", "status_max_duration", limit="99:59:59")
    assert "99:59:59" in text
    assert "{limit}" not in text


def test_translate_tolerates_bad_placeholders():
    # Valeur manquante : le texte reste lisible, sans lever d'exception.
    assert "{limit}" in i18n.translate("fr", "status_max_duration")


def test_translate_fallbacks():
    assert i18n.translate("de", "action_start") == i18n.TRANSLATIONS["fr"]["action_start"]
    assert i18n.translate("fr", "cle_inconnue") == "cle_inconnue"


def test_quit_dialog_and_status_keys_exist():
    required = {
        "app_title",
        "action_start",
        "action_pause",
        "action_reset",
        "action_language",
        "status_ready",
        "status_paused",
        "status_time_up",
        "status_target_reached",
        "dialog_quit_title",
        "dialog_quit_text",
    }
    for language in i18n.LANGUAGES:
        assert required <= set(i18n.TRANSLATIONS[language])
