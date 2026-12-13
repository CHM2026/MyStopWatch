# MyStopWatch

[Français](README.md) · [English](README.en.md) · [العربية](README.ar.md)

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![PySide6](https://img.shields.io/badge/PySide6-6.6%2B-41CD52?logo=qt&logoColor=white)
![License](https://img.shields.io/badge/license-MIT-blue)
![CI](https://github.com/CHM2026/MyStopWatch/actions/workflows/ci.yml/badge.svg)

**MyStopWatch** is a small cross-platform desktop application (Windows, macOS, Linux) built with **PySide6 (Qt)**. It combines a **stopwatch** and a **countdown timer** in a compact, frameless window with an LCD display, light/dark themes, and an end-of-time alert.

## Features

- **Stopwatch**: counts up from `00:00.00`, with an optional `mm:ss` target.
- **Timer**: counts down from a user-defined duration to `00:00.00`.
- **End alert**: beep (`beep.wav`) and window flash, then automatic stop.
- **Compact mode**: shrinks the window to the bare minimum to maximize the displayed time.
- **Light and dark themes** (`themes/dark.qss`, `themes/light.qss`), dark by default.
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
- The `⋮` button in the top-right corner opens the menu: start/pause, reset, switch mode, switch theme, "Always on top", compact mode, minimize, and quit.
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
|---|---|---|
| Stopwatch idle, before start | `300×145` | visible (target time) |
| Stopwatch running or paused | `280×82` | hidden |
| Countdown | `300×145` | visible |
| Stopwatch after `Reset` | `300×145` | visible again |

In compact mode, the status label and the resize grip are hidden. The input field reappears as soon as it becomes useful again (starting a stopwatch or resetting).

### Themes

The menu switches between the **dark** theme (default) and the **light** theme. Styles are loaded from `themes/dark.qss` and `themes/light.qss`, so they can be customized without changing the code.

### Always on top

The "Always on top" option keeps the window above other applications. The setting is remembered between launches.

## Keyboard shortcuts

| Key | Action |
|---|---|
| `Space` | Start / pause |
| `R` | Reset |
| `M` | Switch mode (stopwatch ↔ countdown) |
| `Esc` | Quit (confirmation if a counter is running) |

`Space` also works while the input field has focus.

## End sound (`beep.wav`)

The application plays the `beep.wav` file located in the same folder as `stop_watch.py`.

- File present and readable: played when the target is reached or the timer ends.
- File missing or unreadable: fallback to the system beep (`QApplication.beep()`).

To use a custom sound, replace `beep.wav` with another WAV file compatible with Qt Multimedia, keeping the same filename.

## Saved preferences

Preferences (theme, mode, window size/position, compact mode, "Always on top") are stored in the system's standard configuration directory via `QStandardPaths.AppConfigLocation`.

On Windows, for example:

```text
%LOCALAPPDATA%\MyStopWatch\Chronomètre\settings.ini
```

On first launch, a legacy `settings.ini` located next to the script is migrated automatically. The project's `settings.ini` is therefore not versioned.

## Project structure

```text
MyStopWatch/
├─ stop_watch.py       # Application (UI, logic, themes, preferences)
├─ beep.wav            # End sound (optional but recommended)
├─ themes/
│  ├─ dark.qss         # Dark theme
│  └─ light.qss        # Light theme
├─ requirements.txt    # Python dependencies (PySide6)
├─ README.md           # French documentation
├─ README.en.md        # English documentation
├─ README.ar.md        # Arabic documentation
├─ LICENSE             # MIT license
├─ .gitignore          # Files excluded from the repository
├─ .gitattributes      # Line-ending normalization
└─ .github/
   └─ workflows/
      └─ ci.yml        # CI: compile + offscreen smoke test
```

## Limitations

- The display is limited to `99:59:59` (8 digits). In stopwatch mode, the counter stops cleanly at that duration with a dedicated message.
- Compact stopwatch mode hides the input while running; use `Reset` to enter a new target time.

## Troubleshooting

### No sound when the timer ends

- Make sure `beep.wav` is located next to `stop_watch.py`.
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

## Contributing

Bug reports and improvement suggestions are welcome via GitHub issues. To contribute:

1. Create a branch from `main`.
2. Make changes following the project's style.
3. Check that the application launches (`python stop_watch.py`).
4. Open a pull request describing the change.

## License

Distributed under the **MIT** license. See the [LICENSE](LICENSE) file.

Copyright © 2026 CHM2026.
