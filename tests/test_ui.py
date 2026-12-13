from PySide6.QtCore import QSettings, Qt
from PySide6.QtWidgets import QApplication

import i18n
import stop_watch


def test_compact_chrono_layout(window):
    window.action_compact_mode.trigger()

    assert window.compact_mode is True
    assert (window.width(), window.height()) == (300, 145)
    assert window.input_row.isVisible()
    assert not window.status_label.isVisible()
    assert not window.size_grip.isVisible()

    window.start()

    assert (window.width(), window.height()) == (280, 82)
    assert not window.input_row.isVisible()

    window.pause()
    window.reset()

    assert (window.width(), window.height()) == (300, 145)
    assert window.input_row.isVisible()


def test_compact_countdown_keeps_input(window):
    window.action_compact_mode.trigger()
    window.action_toggle_mode.trigger()

    assert (window.width(), window.height()) == (300, 145)
    assert window.input_row.isVisible()

    window.input_time.setText("00:05")
    window.start()

    assert (window.width(), window.height()) == (300, 145)
    assert window.input_row.isVisible()


def test_normal_mode_shows_all_widgets(window):
    window.action_compact_mode.trigger()
    window.action_compact_mode.trigger()

    assert window.compact_mode is False
    assert (window.width(), window.height()) == (440, 160)
    assert window.input_row.isVisible()
    assert window.status_label.isVisible()
    assert window.size_grip.isVisible()


def test_theme_switch(window):
    assert window.current_theme == "dark"
    assert "#2a2e37" in window.styleSheet().lower()

    window.toggle_theme()

    assert window.current_theme == "light"
    assert "#ffffff" in window.styleSheet().lower()


def test_settings_are_persisted(window, isolated_settings):
    window.toggle_theme()
    window.action_compact_mode.trigger()
    window.action_always_on_top.trigger()
    window.set_language("en")
    window._save_settings()

    assert isolated_settings.is_file()

    second = stop_watch.ChronoFutur()
    second.show()
    QApplication.processEvents()

    assert second.current_theme == "light"
    assert second.compact_mode is True
    assert second.always_on_top is True
    assert second.language == "en"

    second.timer.stop()
    second.close()


def test_language_switch_updates_texts(window):
    window.set_language("en")

    assert window.windowTitle() == "Stopwatch"
    assert window.action_start_pause.text() == "Start"
    assert window.action_reset.text() == "Reset"
    assert window.action_quit.text() == "Quit"
    assert window.action_toggle_theme.text() == "Switch to light theme"
    assert window.action_toggle_mode.text() == "Switch to countdown mode"
    assert window.action_language.text() == "Language"
    assert window.status_label.text() == "Ready."
    assert window.language_actions["en"].isChecked()
    assert not window.language_actions["fr"].isChecked()


def test_language_switch_translates_status_message(window):
    window.start()
    window.pause()
    assert window.status_label.text() == "En pause."

    window.set_language("ar")
    assert window.status_label.text() == "متوقف مؤقتًا."

    window.set_language("en")
    assert window.status_label.text() == "Paused."


def test_arabic_uses_right_to_left_layout(window):
    window.set_language("ar")

    assert window.layoutDirection() == Qt.LayoutDirection.RightToLeft
    # Les chiffres restent lus de gauche à droite.
    assert window.input_time.layoutDirection() == Qt.LayoutDirection.LeftToRight
    assert window.lcd.layoutDirection() == Qt.LayoutDirection.LeftToRight

    window.set_language("fr")
    assert window.layoutDirection() == Qt.LayoutDirection.LeftToRight


def test_language_menu_has_three_languages(window):
    assert set(window.language_actions) == {"fr", "en", "ar"}
    assert window.language_actions["ar"].text() == "العربية"
    assert window.language_menu.actions() == [window.language_actions[code] for code in ("fr", "en", "ar")]


def test_language_choice_is_stored(window, isolated_settings):
    window.set_language("ar")

    settings = QSettings(str(isolated_settings), QSettings.Format.IniFormat)
    assert settings.value("language") == "ar"

    reopened = stop_watch.ChronoFutur()
    reopened.show()
    QApplication.processEvents()
    assert reopened.language == "ar"
    assert reopened.windowTitle() == "ساعة الإيقاف"

    reopened.timer.stop()
    reopened.close()


def test_compact_mode_fits_all_languages(window):
    for language in ("fr", "en", "ar"):
        window.set_language(language)
        window.action_compact_mode.trigger()
        QApplication.processEvents()
        assert (window.width(), window.height()) == (300, 145), language
        window.action_compact_mode.trigger()
        QApplication.processEvents()


def test_application_icon_is_available(window):
    assert stop_watch.ICON_FILE.is_file()
    assert not stop_watch.load_app_icon().isNull()
    assert not window.windowIcon().isNull()


def test_application_display_name_follows_language(window):
    app = QApplication.instance()
    assert isinstance(app, QApplication)

    window.set_language("en")
    assert app.applicationDisplayName() == "Stopwatch"

    window.set_language("ar")
    assert app.applicationDisplayName() == "ساعة الإيقاف"

    window.set_language("fr")
    assert app.applicationDisplayName() == "Chronomètre"


def test_status_with_value_is_retranslated(window):
    window._set_status("status_max_duration", limit="99:59:59")
    assert window.status_label.text() == i18n.translate("fr", "status_max_duration", limit="99:59:59")

    window.set_language("en")
    assert window.status_label.text() == "Maximum duration reached (99:59:59)."

    window.set_language("ar")
    assert window.status_label.text() == i18n.translate("ar", "status_max_duration", limit="99:59:59")


def test_initial_language_falls_back_to_system_language(monkeypatch, isolated_settings):
    # Aucune langue enregistrée : la langue du système est utilisée.
    monkeypatch.setattr(stop_watch, "system_language", lambda: "en")
    fresh = stop_watch.ChronoFutur()
    try:
        assert fresh.language == "en"
        assert fresh.windowTitle() == "Stopwatch"
    finally:
        fresh.timer.stop()
        fresh.close()


def test_unsupported_saved_language_is_ignored(isolated_settings):
    settings = QSettings(str(isolated_settings), QSettings.Format.IniFormat)
    settings.setValue("language", "de")
    settings.sync()

    fresh = stop_watch.ChronoFutur()
    try:
        assert fresh.language == "fr"
    finally:
        fresh.timer.stop()
        fresh.close()
