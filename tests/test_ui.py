from PySide6.QtWidgets import QApplication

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
    window._save_settings()

    assert isolated_settings.is_file()

    second = stop_watch.ChronoFutur()
    second.show()
    QApplication.processEvents()

    assert second.current_theme == "light"
    assert second.compact_mode is True
    assert second.always_on_top is True

    second.timer.stop()
    second.close()
