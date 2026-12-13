#!/usr/bin/env python3
"""Génère les icônes de MyStopWatch (PNG, ICO Windows, ICNS macOS).

Le dessin est réalisé en Python (Pillow) pour rester net à toutes les tailles
et reproductible : carré arrondi sombre, anneau et aiguilles bleus.

Dépendance : ``pip install pillow``

Usage :
    python tools/make_icons.py
"""

from __future__ import annotations

import io
import struct
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

# Palette alignée sur themes/dark.qss
BACKGROUND = (42, 46, 55, 255)      # #2a2e37
BORDER = (61, 69, 82, 255)          # #3d4552
DIAL = (31, 34, 41, 255)            # #1f2229
ACCENT = (107, 168, 255, 255)       # #6ba8ff
HAND = (243, 246, 249, 255)         # #f3f6f9

# Forme recommandée depuis Pillow 9.1 (l'alias LANCZOS reste toléré).
LANCZOS = Image.Resampling.LANCZOS

SUPERSAMPLE = 4
BASE = 1024
S = BASE * SUPERSAMPLE


def _u(value: float) -> int:
    """Convertit une coordonnée de la grille 1024 vers le canevas suréchantillonné."""
    return int(round(value * SUPERSAMPLE))


def _line(draw: ImageDraw.ImageDraw, start: tuple[float, float], end: tuple[float, float], width: float, fill) -> None:
    """Trait à extrémités arrondies."""
    draw.line([(_u(start[0]), _u(start[1])), (_u(end[0]), _u(end[1]))], fill=fill, width=_u(width))
    radius = width / 2
    for x, y in (start, end):
        draw.ellipse(
            (_u(x - radius), _u(y - radius), _u(x + radius), _u(y + radius)),
            fill=fill,
        )


def draw_icon() -> Image.Image:
    """Dessine l'icône en 1024×1024 (avec suréchantillonnage)."""
    image = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)

    margin = 34
    draw.rounded_rectangle(
        (_u(margin), _u(margin), _u(BASE - margin), _u(BASE - margin)),
        radius=_u(210),
        fill=BACKGROUND,
        outline=BORDER,
        width=_u(10),
    )

    center = (512, 566)
    dial_radius = 318
    ring_width = 58

    # Cadran.
    draw.ellipse(
        (
            _u(center[0] - dial_radius),
            _u(center[1] - dial_radius),
            _u(center[0] + dial_radius),
            _u(center[1] + dial_radius),
        ),
        fill=DIAL,
        outline=ACCENT,
        width=_u(ring_width),
    )

    # Couronne (bouton de commande au-dessus du cadran).
    draw.rounded_rectangle(
        (_u(410), _u(128), _u(614), _u(262)),
        radius=_u(46),
        fill=ACCENT,
    )

    # Repères cardinaux.
    for angle_x, angle_y in ((0, -1), (1, 0), (0, 1), (-1, 0)):
        inner = 232
        outer = 282
        _line(
            draw,
            (center[0] + angle_x * inner, center[1] + angle_y * inner),
            (center[0] + angle_x * outer, center[1] + angle_y * outer),
            width=22,
            fill=HAND,
        )

    # Aiguilles : grande vers le haut, petite vers 2 heures.
    _line(draw, center, (center[0], center[1] - 196), width=54, fill=HAND)
    _line(draw, center, (center[0] + 136, center[1] - 118), width=44, fill=ACCENT)
    draw.ellipse(
        (
            _u(center[0] - 44),
            _u(center[1] - 44),
            _u(center[0] + 44),
            _u(center[1] + 44),
        ),
        fill=HAND,
    )

    return image.resize((BASE, BASE), LANCZOS)


def write_icns(image: Image.Image, path: Path) -> None:
    """Écrit un conteneur ICNS (PNG) compatible macOS 10.7+."""
    # (type, taille en pixels)
    variants = [
        (b"icp4", 16),
        (b"icp5", 32),
        (b"icp6", 64),
        (b"ic07", 128),
        (b"ic08", 256),
        (b"ic09", 512),
        (b"ic10", 1024),
        (b"ic11", 32),
        (b"ic12", 64),
        (b"ic13", 256),
        (b"ic14", 512),
    ]
    cache: dict[int, bytes] = {}
    entries = []
    for code, size in variants:
        if size not in cache:
            buffer = io.BytesIO()
            image.resize((size, size), LANCZOS).save(buffer, format="PNG")
            cache[size] = buffer.getvalue()
        payload = cache[size]
        entries.append(code + struct.pack(">I", len(payload) + 8) + payload)

    body = b"".join(entries)
    path.write_bytes(b"icns" + struct.pack(">I", len(body) + 8) + body)


def main() -> int:
    ASSETS.mkdir(parents=True, exist_ok=True)
    icon = draw_icon()

    png_path = ASSETS / "icon.png"
    icon.save(png_path, format="PNG", optimize=True)
    print(f"écrit {png_path.relative_to(ROOT)} ({png_path.stat().st_size} octets)")

    ico_path = ASSETS / "icon.ico"
    icon.save(
        ico_path,
        format="ICO",
        sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
    )
    print(f"écrit {ico_path.relative_to(ROOT)} ({ico_path.stat().st_size} octets)")

    icns_path = ASSETS / "icon.icns"
    write_icns(icon, icns_path)
    print(f"écrit {icns_path.relative_to(ROOT)} ({icns_path.stat().st_size} octets)")

    preview = ASSETS / "icon-preview.png"
    sheet = Image.new("RGBA", (16 + 32 + 64 + 128 + 4 * 8, 128), (255, 255, 255, 0))
    x = 0
    for size in (16, 32, 64, 128):
        sheet.paste(icon.resize((size, size), LANCZOS), (x, 0))
        x += size + 8
    sheet.save(preview, format="PNG")
    print(f"écrit {preview.relative_to(ROOT)} (aperçu 16/32/64/128 px)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
