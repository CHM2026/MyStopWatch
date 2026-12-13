#!/usr/bin/env python3
"""Construit l'exécutable autonome de MyStopWatch avec PyInstaller."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def platform_icon() -> Path | None:
    """Icône adaptée au système cible : ICO (Windows), ICNS (macOS), PNG (Linux)."""
    if sys.platform == "win32":
        name = "icon.ico"
    elif sys.platform == "darwin":
        name = "icon.icns"
    else:
        name = "icon.png"
    icon = ROOT / "assets" / name
    return icon if icon.is_file() else None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--onedir",
        action="store_true",
        help="Créer un dossier autonome (démarrage plus rapide) au lieu d'un fichier unique.",
    )
    parser.add_argument(
        "--console",
        action="store_true",
        help="Conserver la console (utile pour le débogage).",
    )
    args = parser.parse_args()

    separator = os.pathsep  # ';' sous Windows, ':' ailleurs.
    command = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--onedir" if args.onedir else "--onefile",
        "--console" if args.console else "--windowed",
    ]

    icon = platform_icon()
    if icon is not None:
        command += ["--icon", str(icon)]
    else:
        print("Icône introuvable : l'exécutable sera construit sans icône personnalisée.")

    command += [
        "--name",
        "MyStopWatch",
        "--add-data",
        f"{ROOT / 'themes'}{separator}themes",
        "--add-data",
        f"{ROOT / 'beep.wav'}{separator}.",
        "--add-data",
        f"{ROOT / 'assets' / 'icon.png'}{separator}assets",
        str(ROOT / "stop_watch.py"),
    ]

    print("Commande :", " ".join(command))
    result = subprocess.call(command, cwd=ROOT)
    if result == 0:
        print(f"\nTerminé. Sortie dans : {ROOT / 'dist'}")
    return result


if __name__ == "__main__":
    raise SystemExit(main())
