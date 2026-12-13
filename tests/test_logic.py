import pytest

import stop_watch
from stop_watch import ChronoFutur


@pytest.mark.parametrize(
    ("milliseconds", "expected"),
    [
        (0, "00:00.00"),
        (10, "00:00.01"),
        (1_000, "00:01.00"),
        (90_500, "01:30.50"),
        (5_999_990, "99:59.99"),
        (6_000_000, "01:40:00"),
        (359_999_000, "99:59:59"),
        (360_000_000, "99:59:59"),
        (-500, "00:00.00"),
    ],
)
def test_format_ms(milliseconds, expected):
    assert ChronoFutur._format_ms(milliseconds) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("00:45", 45_000),
        ("01:30", 90_000),
        ("12:34", 754_000),
        ("99:59", 5_999_000),
        ("00:00", 0),
        ("99:60", None),
    ],
)
def test_parse_countdown(window, text, expected):
    window.input_time.setText(text)
    assert window.parse_countdown() == expected


def test_parse_empty_input(window):
    window.input_time.clear()
    assert window.parse_countdown() is None


def test_reset_action_requires_valid_input(window):
    assert not window.action_reset.isEnabled()

    window.input_time.setText("00:10")
    assert window.action_reset.isEnabled()

    window.input_time.setText("00:00")
    assert not window.action_reset.isEnabled()

    window.input_time.clear()
    assert not window.action_reset.isEnabled()


def test_resources_are_available():
    assert stop_watch.THEMES_FOLDER.is_dir()
    assert (stop_watch.THEMES_FOLDER / "dark.qss").is_file()
    assert (stop_watch.THEMES_FOLDER / "light.qss").is_file()
    assert stop_watch.BEEP_FILE.is_file()


def test_frozen_directories(monkeypatch, tmp_path):
    executable = tmp_path / "MyStopWatch.exe"
    monkeypatch.setattr(stop_watch.sys, "frozen", True, raising=False)
    monkeypatch.setattr(stop_watch.sys, "_MEIPASS", str(tmp_path / "bundle"), raising=False)
    monkeypatch.setattr(stop_watch.sys, "executable", str(executable))

    app_dir, resource_dir = stop_watch._app_directories()

    assert app_dir == tmp_path
    assert resource_dir == tmp_path / "bundle"
