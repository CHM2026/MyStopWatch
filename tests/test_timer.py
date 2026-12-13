import pytest
from PySide6.QtWidgets import QMessageBox

import i18n
from stop_watch import ChronoFutur


def test_chrono_start_and_pause(window):
    window.input_time.clear()
    window.start()

    assert window.timer.isActive()
    assert window.action_start_pause.text() == "Pause"

    window.pause()

    assert not window.timer.isActive()
    assert window.action_start_pause.text() == "Démarrer"
    assert window.status_label.text() == i18n.translate("fr", "status_paused")


def test_reset_returns_to_initial_state(window):
    window.input_time.setText("00:10")
    window.start()
    window.pause()
    window.reset()

    assert window.elapsed_ms == 0
    assert window.chrono_target_ms is None
    assert not window.timer.isActive()
    assert window._countdown_text_is_empty()
    assert not window.action_reset.isEnabled()


def test_chrono_stops_at_target(window, qtbot, monkeypatch):
    monkeypatch.setattr(window, "_play_sound_safe", lambda: None)
    monkeypatch.setattr(window, "flash", lambda: None)

    window.input_time.setText("00:01")
    window.start()

    assert window.chrono_target_ms == 1_000
    qtbot.waitUntil(lambda: not window.timer.isActive(), timeout=3_000)

    assert window.elapsed_ms == 1_000
    assert window.status_label.text() == i18n.translate("fr", "status_target_reached")
    assert window.chrono_target_ms is None


def test_countdown_stops_at_zero(window, qtbot, monkeypatch):
    monkeypatch.setattr(window, "_play_sound_safe", lambda: None)
    monkeypatch.setattr(window, "flash", lambda: None)

    window.action_toggle_mode.trigger()
    window.input_time.setText("00:01")
    window.start()

    qtbot.waitUntil(lambda: not window.timer.isActive(), timeout=3_000)

    assert window.countdown_ms == 0
    assert window.countdown_started is False
    assert window.status_label.text() == i18n.translate("fr", "status_time_up")


def test_countdown_rejects_invalid_input(window):
    window.action_toggle_mode.trigger()
    window.input_time.setText("99:60")
    window.start()

    assert not window.timer.isActive()
    assert window.input_time.property("invalid") is True
    assert window.status_label.text() == i18n.translate("fr", "status_invalid_format")


def test_countdown_rejects_zero(window):
    window.action_toggle_mode.trigger()
    window.input_time.setText("00:00")
    window.start()

    assert not window.timer.isActive()
    assert window.status_label.text() == i18n.translate("fr", "status_must_be_positive")


def test_close_requires_confirmation_while_running(window, monkeypatch):
    window.start()
    assert window.timer.isActive()

    monkeypatch.setattr(
        QMessageBox,
        "warning",
        lambda *args, **kwargs: QMessageBox.StandardButton.No,
    )
    assert window.close() is False
    assert window.timer.isActive()

    monkeypatch.setattr(
        QMessageBox,
        "warning",
        lambda *args, **kwargs: QMessageBox.StandardButton.Yes,
    )
    assert window.close() is True
    assert not window.timer.isActive()
