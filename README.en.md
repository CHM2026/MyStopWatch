# MyStopWatch

<p align="center"><img src="assets/icon.png" width="96" alt="MyStopWatch icon"></p>

[Français](README.md) · [English](README.en.md) · [العربية](README.ar.md)

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![PySide6](https://img.shields.io/badge/PySide6-6.6%2B-41CD52?logo=qt&logoColor=white)
![License](https://img.shields.io/badge/license-MIT-blue)
![CI](https://github.com/CHM2026/MyStopWatch/actions/workflows/ci.yml/badge.svg)
![Build](https://github.com/CHM2026/MyStopWatch/actions/workflows/build.yml/badge.svg)

**MyStopWatch** is a small cross-platform desktop application (Windows, macOS, Linux) built with **PySide6 (Qt)**. It combines a **stopwatch** and a **countdown timer** in a compact, frameless window with an LCD display, light/dark themes, and an end-of-time alert.

## Features

- **Stopwatch**: counts up from `00:00.00`, with an optional `mm:ss` target.
- **Timer**: counts down from a user-defined duration to `00:00.00`.
- **End alert**: beep (`beep.wav`) and window flash, then automatic stop.
- **Compact mode**: shrinks the window to the bare minimum to maximize the displayed time.
- **Light and dark themes** (`themes/dark.qss`, `themes/light.qss`), dark by default.
- **Three-language interface** — English, French and Arabic (with right-to-left layout) — switchable live and remembered.
- **Dedicated icon** for the window, the Windows/macOS executables and the documentation.
- **Frameless window** draggable with the mouse, with a resize grip and an "Always on top" option.
- **Validated input**: the `Reset` action stays disabled while the time is invalid.
- **Close confirmation** when a counter is still running.
- **Keyboard shortcuts** to control everything without the mouse.

## Prerequisites

- Python **3.10+**
- `pip`
- A Qt-compatible desktop environment

> PySide6 bundles the required Qt libraries. The `QtMultimedia` module is used for sound; if unavailable, a system beep is used as a fallback.

## Installation

Clone the repository, then create and activate a virtual environment:

```bash
git clone https://github.com/CHM2026/MyStopWatch.git
cd MyStopWatch
```

### Windows (PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### macOS / Linux (bash/zsh)

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Running

```bash
python stop_watch.py
```

On Windows (with the virtual environment activated):

```powershell
python .\stop_watch.py
```

## Usage

### Interface

- The LCD display takes up most of the window.
- The `⋮` button in the top-right corner opens the menu: start/pause, reset, switch mode, switch theme, language, "Always on top", compact mode, minimize, and quit.
- Drag the LCD or the window background to move the window.
- In normal mode, a grip in the bottom-right corner resizes the window.

### Stopwatch mode

1. Leave the field empty for a plain stopwatch, or enter a target time (`mm:ss`, e.g. `01:30`).
2. Start with `Start`, `Space`, or a click on the LCD.
3. `Pause` freezes the time; `Reset` returns to `00:00.00` and clears the input.

With a target, the application beeps and flashes when the target is reached, then stops exactly on it.

### Countdown mode

1. Switch to countdown mode from the menu (or press `M`).
2. Enter a duration in `mm:ss` format (e.g. `00:45`).
3. Start: the time counts down to `00:00.00`, then beep/flash and stop.

### Compact mode

Compact mode is enabled from the menu. The window is automatically kept within the available screen area when its size changes.

| Context | Size | `mm:ss` input |
| --- | --- | --- |
| Stopwatch idle, before start | `300×145` | visible (target time) |
| Stopwatch running or paused | `280×82` | hidden |
| Countdown | `300×145` | visible |
| Stopwatch after `Reset` | `300×145` | visible again |

In compact mode, the status label and the resize grip are hidden. The input field reappears as soon as it becomes useful again (starting a stopwatch or resetting).

### Themes

The menu switches between the **dark** theme (default) and the **light** theme. Styles are loaded from `themes/dark.qss` and `themes/light.qss`, so they can be customized without changing the code.

### Languages

The application is available in **English**, **French** and **Arabic**. The `Language` submenu lists each language written in its own language: `Français`, `English`, `العربية`.

- On first launch, the system language is used if it is supported; otherwise French.
- The change is immediate, without restarting, and the choice is stored in the preferences.
- In Arabic, the whole interface switches to **right-to-left** (labels, menu, layout). The `mm:ss` input and the LCD display remain read left to right, like numbers.

Translations are centralized in `i18n.py` (one entry per language and per key). To add a language, simply add its code to `LANGUAGES`, its name to `LANGUAGE_NAMES` and a translation block: the tests automatically check that every language has the same keys.

### Always on top

The "Always on top" option keeps the window above other applications. The setting is remembered between launches.

## Keyboard shortcuts

| Key | Action |
| --- | --- |
| `Space` | Start / pause |
| `R` | Reset |
| `M` | Switch mode (stopwatch ↔ countdown) |
| `Esc` | Quit (confirmation if a counter is running) |

`Space` also works while the input field has focus.

## End sound (`beep.wav`)

The application plays the `beep.wav` file located next to the application (inside the `_MEIPASS` bundle for the packaged version).

- File present and readable: played when the target is reached or the timer ends.
- File missing or unreadable: fallback to the system beep (`QApplication.beep()`).

To use a custom sound, replace `beep.wav` with another WAV file compatible with Qt Multimedia, keeping the same filename.

## Saved preferences

Preferences (theme, language, mode, window size/position, compact mode, "Always on top") are stored in the system's standard configuration directory via `QStandardPaths.AppConfigLocation`.

On Windows, for example:

```text
%LOCALAPPDATA%\MyStopWatch\Chronomètre\settings.ini
```

On first launch, a legacy `settings.ini` located next to the script is migrated automatically. The project's `settings.ini` is therefore not versioned.

## Project structure

```text
MyStopWatch/
├─ stop_watch.py          # Application (UI, logic, themes, preferences)
├─ i18n.py                # French / English / Arabic translations
├─ beep.wav               # End sound (optional but recommended)
├─ build.py               # Executable build (PyInstaller)
├─ assets/
│  ├─ icon.png            # 1024 px source icon (window, Linux, README)
│  ├─ icon.ico            # Windows icon (16 to 256 px)
│  └─ icon.icns           # macOS icon
├─ themes/
│  ├─ dark.qss            # Dark theme
│  └─ light.qss           # Light theme
├─ tests/
│  ├─ conftest.py         # Shared fixtures (offscreen Qt, isolated preferences)
│  ├─ test_i18n.py        # Translation coverage and consistency
│  ├─ test_logic.py       # Formatting, input parsing, resources
│  ├─ test_timer.py       # Stopwatch, countdown, close handling
│  └─ test_ui.py          # Compact mode, themes, languages, persistence
├─ tools/
│  └─ make_icons.py       # Regenerates assets/ (PNG, ICO, ICNS) via Pillow
├─ requirements.txt       # Runtime dependencies (PySide6)
├─ requirements-dev.txt   # Test dependencies (pytest, pytest-qt)
├─ requirements-build.txt # Build dependencies (PyInstaller)
├─ README.md              # French documentation
├─ README.en.md           # English documentation
├─ README.ar.md           # Arabic documentation
├─ LICENSE                # MIT license
├─ .gitignore             # Files excluded from the repository
├─ .gitattributes         # Line-ending normalization
└─ .github/
   └─ workflows/
      ├─ ci.yml           # CI: compile + offscreen tests
      └─ build.yml        # Windows/Linux/macOS executables + release
```

## Limitations

- The display is limited to `99:59:59` (8 digits). In stopwatch mode, the counter stops cleanly at that duration with a dedicated message.
- Compact stopwatch mode hides the input while running; use `Reset` to enter a new target time.

## Troubleshooting

### No sound when the timer ends

- Make sure `beep.wav` is located next to the application. In a packaged build it is embedded in the executable.
- Check the system volume and audio output.
- If the file cannot be played, the application automatically uses the system beep.

### FFmpeg message in the console

Qt may print a line such as:

```text
qt.multimedia.ffmpeg: Using Qt multimedia with FFmpeg version ...
```

This is an informational message about the multimedia backend, not an error. The application disables it by default; to hide it manually in another context:

```powershell
$env:QT_LOGGING_RULES="qt.multimedia.ffmpeg=false"
python .\stop_watch.py
```

### PySide6 installation error

- Check the Python version (`python --version`).
- If it is very recent, try a more common Python version (e.g. 3.12 or 3.13) to get prebuilt wheels.

## Security and reliability

- No shell command execution from the UI.
- No use of `eval` or `exec`.
- Audio loading is restricted to the expected local file (`beep.wav` in the application folder).
- User input validation (`mm:ss`) and confirmation before closing while running.

## Prebuilt executables

Windows, Linux and macOS binaries are built automatically by GitHub Actions.

- **Released version**: download the archive for your system from the [Releases](https://github.com/CHM2026/MyStopWatch/releases) section: `MyStopWatch-windows-x64.zip`, `MyStopWatch-linux-x64.zip`, `MyStopWatch-macos-x64.zip` (Intel, also runs on Apple Silicon via Rosetta 2) or `MyStopWatch-macos-arm64.zip` (native Apple Silicon, when available).
- **Latest development build**: [Actions](https://github.com/CHM2026/MyStopWatch/actions/workflows/build.yml) tab → latest run → `MyStopWatch-windows-latest`, `MyStopWatch-ubuntu-latest`, `MyStopWatch-macos-15-intel` or `MyStopWatch-macos-latest` artifacts.

The Apple Silicon macOS build is optional: when GitHub arm64 runners are saturated, the release is still published (the Intel build runs via Rosetta 2).

No Python installation is required: unzip the archive and run `MyStopWatch` (`MyStopWatch.exe` on Windows).

> The executables are not code-signed. Windows SmartScreen or macOS Gatekeeper may show a warning; you must explicitly allow the application.

## Tests

The test suite covers the logic (formatting, input parsing), the timer (start, pause, stop at target, close confirmation), the UI (compact mode, themes, languages, preference persistence) and the translations (same set of keys in all three languages, no empty strings). Tests run offscreen, without any visible window.

```bash
pip install -r requirements-dev.txt
python -m pytest -q
```

The tests force the Qt `offscreen` platform automatically: no window opens and no graphical server is required. To use another platform, set `QT_QPA_PLATFORM` before running `pytest`.

Preference files are never touched: each test works in an isolated temporary directory.

## Building the executable

The `build.py` script wraps PyInstaller with the right options (no console window, `themes/`, `beep.wav` and `assets/icon.png` bundled):

```bash
pip install -r requirements-build.txt
python build.py
```

The result is written to `dist/`:

| Option | Result |
| --- | --- |
| *(none)* | Single file `dist/MyStopWatch.exe` (Windows) or `dist/MyStopWatch` (Linux/macOS) |
| `--onedir` | Standalone folder, faster startup |
| `--console` | Keeps the console for debugging |

The executable icon is chosen automatically for the platform: `assets/icon.ico` (Windows), `assets/icon.icns` (macOS) or `assets/icon.png` (Linux).

The executable must be built on the target system: a Windows binary cannot be produced from Linux, and vice versa. The `.github/workflows/build.yml` workflow handles all three platforms.

## Icon

The three files in `assets/` are generated from a single vector drawing (dark rounded square, blue ring and hands, dark theme palette). To regenerate them after changing the drawing:

```bash
pip install pillow
python tools/make_icons.py
```

The script produces `icon.png` (1024 px), `icon.ico` (16 to 256 px) and `icon.icns` (16 to 1024 px), plus an `icon-preview.png` preview to check legibility at small sizes.

## Contributing

Bug reports and improvement suggestions are welcome via GitHub issues. To contribute:

1. Create a branch from `main`.
2. Make changes following the project's style.
3. Check that the application launches (`python stop_watch.py`) and that the tests pass (`python -m pytest -q`).
4. Open a pull request describing the change.

## License

Distributed under the **MIT** license. See the [LICENSE](LICENSE) file.

Copyright © 2026 CHM2026.
