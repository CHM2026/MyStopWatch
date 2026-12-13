import os

# Les tests doivent fonctionner sans écran (localement et en CI).
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtWidgets import QApplication

import stop_watch


@pytest.fixture(autouse=True)
def isolated_settings(tmp_path, monkeypatch):
    """Empêche les tests de lire ou d'écrire les préférences de l'utilisateur."""
    settings_file = tmp_path / "settings.ini"
    monkeypatch.setattr(stop_watch.ChronoFutur, "_settings_path", lambda self: settings_file)
    # Langue déterministe : les tests ne dépendent pas de la locale de la machine.
    monkeypatch.setattr(stop_watch, "system_language", lambda: "fr")
    return settings_file


@pytest.fixture
def window(qapp):
    """Fenêtre fraîche, fermée proprement à la fin du test."""
    win = stop_watch.ChronoFutur()
    win.show()
    QApplication.processEvents()
    yield win

    # Arrêté avant la fermeture pour éviter la confirmation de fermeture.
    win.timer.stop()
    win.close()
