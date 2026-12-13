import os
import re
import shutil
import sys
from pathlib import Path
from typing import Any

os.environ.setdefault("QT_LOGGING_RULES", "qt.multimedia.ffmpeg=false")

from PySide6.QtCore import (
    QByteArray,
    QEasingCurve,
    QElapsedTimer,
    QEvent,
    QLocale,
    QObject,
    QPoint,
    QPropertyAnimation,
    QSettings,
    QStandardPaths,
    QTimer,
    QUrl,
    Qt,
)
from PySide6.QtGui import (
    QAction,
    QActionGroup,
    QCloseEvent,
    QFont,
    QIcon,
    QKeyEvent,
    QKeySequence,
    QMouseEvent,
    QResizeEvent,
)
from PySide6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLabel,
    QLCDNumber,
    QLineEdit,
    QMainWindow,
    QMenu,
    QMessageBox,
    QSizeGrip,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

_SoundEffectClass: Any = None
try:
    from PySide6.QtMultimedia import QSoundEffect as _SoundEffectClass
except Exception:
    _SoundEffectClass = None

import i18n


# Nom utilisé pour le dossier de configuration : conservé même si l'interface
# change de langue, afin de ne pas déplacer les préférences existantes.
APP_NAME = "Chronomètre"
APP_VERSION = "1.3.0"
ORG_NAME = "MyStopWatch"


def _app_directories() -> tuple[Path, Path]:
    """Retourne (dossier de l'application, dossier des ressources embarquées)."""
    if getattr(sys, "frozen", False):
        app_dir = Path(sys.executable).resolve().parent
        resource_dir = Path(getattr(sys, "_MEIPASS", app_dir))
        return app_dir, resource_dir
    base = Path(__file__).resolve().parent
    return base, base


APP_DIR, RESOURCE_DIR = _app_directories()
THEMES_FOLDER = RESOURCE_DIR / "themes"
ASSETS_FOLDER = RESOURCE_DIR / "assets"
ICON_FILE = ASSETS_FOLDER / "icon.png"
BEEP_FILE = RESOURCE_DIR / "beep.wav"
SETTINGS_FILE = APP_DIR / "settings.ini"
MAX_MINUTES = 99
MAX_SECONDS = 59
TICK_MS = 10
FLASH_DURATION_MS = 300
# Durée maximale affichable sur 8 digits (99:59:59).
MAX_DISPLAY_MS = ((MAX_MINUTES * 60) + MAX_SECONDS) * 60 * 1000 + MAX_SECONDS * 1000


class ChronoFutur(QMainWindow):
    """Chronomètre / minuteur simple, robuste et multiplateforme."""

    def __init__(self) -> None:
        super().__init__()

        # --- Langue (chargée avant la construction de l'interface) ---
        self.language = self._initial_language()

        self.setWindowTitle(self._t("app_title"))
        self.setWindowFlag(Qt.WindowType.FramelessWindowHint, True)
        self.setMinimumSize(420, 155)

        icon = load_app_icon()
        if not icon.isNull():
            self.setWindowIcon(icon)

        # --- État ---
        self.elapsed_ms = 0
        self.countdown_ms = 0
        self.chrono_target_ms: int | None = None
        self.mode_countdown = False
        self.countdown_started = False
        self._elapsed_origin = 0
        self._countdown_origin = 0
        self._clock = QElapsedTimer()
        self.current_theme = "dark"
        self.always_on_top = False
        self.compact_mode = False
        self._status_key = "status_ready"
        self._status_values: dict[str, Any] = {}
        self._drag_pos: QPoint | None = None
        self._lcd_press_pos: QPoint | None = None
        self._lcd_dragging = False

        # --- Timer ---
        self.timer = QTimer(self)
        self.timer.setInterval(TICK_MS)
        self.timer.timeout.connect(self.update_time)

        # --- Widgets ---
        central = QWidget(self)
        central.setObjectName("centralWidget")
        self.setCentralWidget(central)

        # --- Actions / Menu ---
        self._build_menu(central)

        self.lcd = QLCDNumber(central)
        self.lcd.setDigitCount(8)
        self.lcd.setSegmentStyle(QLCDNumber.SegmentStyle.Flat)
        self.lcd.display("00:00.00")
        self.lcd.setMinimumHeight(56)
        self.lcd.setMaximumHeight(64)
        self.lcd.setCursor(Qt.CursorShape.PointingHandCursor)
        self.lcd.setToolTip(self._t("lcd_tooltip"))
        self.lcd.installEventFilter(self)

        self.input_label = QLabel(self._t("input_label"), central)
        self.input_time = QLineEdit(central)
        self.input_time.setPlaceholderText(self._t("input_placeholder"))
        self.input_time.setInputMask("00:00;_")
        self.input_time.setMaxLength(5)
        # Le masque numérique reste lu de gauche à droite, même en interface RTL.
        self.input_time.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.input_time.textChanged.connect(self.on_countdown_text_changed)
        self.input_time.returnPressed.connect(self.toggle_start_pause)
        self.input_time.installEventFilter(self)

        self.status_label = QLabel(self._t("status_ready"), central)
        self.status_label.setObjectName("statusLabel")
        self.status_label.setWordWrap(True)

        # --- Mise en page ---
        layout = QVBoxLayout(central)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(8)

        top_layout = QHBoxLayout()
        top_layout.setSpacing(6)
        top_layout.addWidget(self.lcd, 1)
        top_layout.addWidget(self.menu_button, 0, Qt.AlignmentFlag.AlignTop)
        layout.addLayout(top_layout)

        self.input_row = QWidget(central)
        input_layout = QHBoxLayout(self.input_row)
        input_layout.setContentsMargins(0, 0, 0, 0)
        input_layout.setSpacing(8)
        input_layout.addWidget(self.input_label)
        input_layout.addWidget(self.input_time)
        layout.addWidget(self.input_row)

        layout.addWidget(self.status_label)

        # Poignée de redimensionnement (fenêtre sans cadre), masquée en mode compact.
        self.size_grip = QSizeGrip(central)
        self.size_grip.setFixedSize(16, 16)
        self.size_grip.setToolTip(self._t("grip_tooltip"))

        # --- Son (optionnel) ---
        self.sound = self._init_sound()

        # --- Animation ---
        self.flash_anim = QPropertyAnimation(self, b"windowOpacity", self)
        self.flash_anim.setDuration(FLASH_DURATION_MS)
        self.flash_anim.setStartValue(1.0)
        self.flash_anim.setKeyValueAt(0.5, 0.35)
        self.flash_anim.setEndValue(1.0)
        self.flash_anim.setEasingCurve(QEasingCurve.Type.InOutQuad)

        # Police avec repli multiplateforme initialisée une seule fois.
        font = QFont()
        font.setFamilies(["Segoe UI", "Noto Sans", "DejaVu Sans", "Arial"])
        font.setPointSize(10)
        self.setFont(font)

        self._load_settings()
        self._apply_layout_direction()
        self._apply_style()
        self._retranslate()
        self._sync_controls()

    # ---------------- UI ----------------
    def _t(self, key: str, **values: object) -> str:
        """Texte traduit dans la langue courante."""
        return i18n.translate(self.language, key, **values)

    def _build_menu(self, parent: QWidget) -> None:
        menu = QMenu(parent)
        self.menu = menu

        self.action_start_pause = QAction(self)
        self.action_start_pause.triggered.connect(self.toggle_start_pause)
        menu.addAction(self.action_start_pause)

        self.action_reset = QAction(self)
        self.action_reset.triggered.connect(self.reset)
        menu.addAction(self.action_reset)

        menu.addSeparator()

        self.action_toggle_mode = QAction(self)
        self.action_toggle_mode.triggered.connect(self.toggle_mode)
        menu.addAction(self.action_toggle_mode)

        self.action_toggle_theme = QAction(self)
        self.action_toggle_theme.triggered.connect(self.toggle_theme)
        menu.addAction(self.action_toggle_theme)

        # Sous-menu des langues : chaque nom est écrit dans sa propre langue.
        self.action_language = QAction(self)
        self.language_menu = QMenu(parent)
        self.language_menu.setObjectName("languageMenu")
        self.action_language.setMenu(self.language_menu)
        menu.addAction(self.action_language)

        self.language_group = QActionGroup(self)
        self.language_group.setExclusive(True)
        self.language_actions: dict[str, QAction] = {}
        for code in i18n.LANGUAGES:
            action = QAction(i18n.LANGUAGE_NAMES[code], self)
            action.setCheckable(True)
            action.setData(code)
            action.triggered.connect(lambda _checked=False, c=code: self.set_language(c))
            self.language_group.addAction(action)
            self.language_menu.addAction(action)
            self.language_actions[code] = action

        menu.addSeparator()

        self.action_always_on_top = QAction(self)
        self.action_always_on_top.setCheckable(True)
        self.action_always_on_top.triggered.connect(self.toggle_always_on_top)
        menu.addAction(self.action_always_on_top)

        self.action_compact_mode = QAction(self)
        self.action_compact_mode.setCheckable(True)
        self.action_compact_mode.triggered.connect(self.toggle_compact_mode)
        menu.addAction(self.action_compact_mode)

        menu.addSeparator()

        self.action_minimize = QAction(self)
        self.action_minimize.triggered.connect(self.showMinimized)
        menu.addAction(self.action_minimize)

        self.action_quit = QAction(self)
        self.action_quit.triggered.connect(self.close)
        menu.addAction(self.action_quit)

        # Raccourcis clavier (rattachés à la fenêtre pour fonctionner menu fermé)
        self.action_start_pause.setShortcut(QKeySequence(Qt.Key.Key_Space))
        self.action_reset.setShortcut(QKeySequence("R"))
        self.action_toggle_mode.setShortcut(QKeySequence("M"))
        self.action_quit.setShortcut(QKeySequence(Qt.Key.Key_Escape))
        self.addActions([
            self.action_start_pause,
            self.action_reset,
            self.action_toggle_mode,
            self.action_toggle_theme,
            self.action_always_on_top,
            self.action_compact_mode,
            self.action_quit,
        ])

        self.menu_button = QToolButton(parent)
        self.menu_button.setObjectName("menuButton")
        self.menu_button.setText("⋮")
        self.menu_button.setToolTip(self._t("menu_tooltip"))
        self.menu_button.setAccessibleName(self._t("menu_tooltip"))
        self.menu_button.setAutoRaise(True)
        self.menu_button.setFixedSize(28, 28)
        self.menu_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.menu_button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        self.menu_button.setMenu(menu)

    def _retranslate(self) -> None:
        """Applique la langue courante à tous les textes visibles."""
        self.setWindowTitle(self._t("app_title"))
        app = QApplication.instance()
        if isinstance(app, QApplication):
            # Nom affiché par le système (barre des tâches, gestionnaire de fenêtres).
            app.setApplicationDisplayName(self._t("app_title"))
        self.lcd.setToolTip(self._t("lcd_tooltip"))
        self.input_label.setText(self._t("input_label"))
        self.input_time.setPlaceholderText(self._t("input_placeholder"))
        self.status_label.setText(i18n.translate(self.language, self._status_key, **self._status_values))
        self.size_grip.setToolTip(self._t("grip_tooltip"))
        self.menu_button.setToolTip(self._t("menu_tooltip"))
        self.menu_button.setAccessibleName(self._t("menu_tooltip"))
        self.action_language.setText(self._t("action_language"))
        self.action_reset.setText(self._t("action_reset"))
        self.action_always_on_top.setText(self._t("action_always_on_top"))
        self.action_compact_mode.setText(self._t("action_compact"))
        self.action_minimize.setText(self._t("action_minimize"))
        self.action_quit.setText(self._t("action_quit"))
        for code, action in self.language_actions.items():
            action.setChecked(code == self.language)
        self._sync_action_labels()
        self._sync_controls()

    def _apply_layout_direction(self) -> None:
        """Passe l'interface en droite-à-gauche pour l'arabe."""
        direction = Qt.LayoutDirection.RightToLeft if i18n.is_rtl(self.language) else Qt.LayoutDirection.LeftToRight
        self.setLayoutDirection(direction)
        # Chiffres et masque mm:ss toujours en lecture gauche-droite.
        self.input_time.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.lcd.setLayoutDirection(Qt.LayoutDirection.LeftToRight)

    def set_language(self, code: str) -> None:
        """Change la langue de l'interface et mémorise le choix."""
        language = i18n.normalize_language(code)
        if language == self.language:
            return
        self.language = language
        self._apply_layout_direction()
        self._retranslate()
        self._save_settings()

    def eventFilter(self, watched: QObject, event: QEvent) -> bool:
        if watched is self.input_time and isinstance(event, QKeyEvent) and event.type() == QEvent.Type.KeyPress:
            if event.key() == Qt.Key.Key_Space:
                self.toggle_start_pause()
                return True
        elif watched is self.lcd and isinstance(event, QMouseEvent):
            etype = event.type()
            if etype == QEvent.Type.MouseButtonPress and event.button() == Qt.MouseButton.LeftButton:
                press_pos = event.globalPosition().toPoint()
                self._lcd_press_pos = press_pos
                self._lcd_dragging = False
                self._drag_pos = press_pos - self.frameGeometry().topLeft()
                return True
            if etype == QEvent.Type.MouseMove and (event.buttons() & Qt.MouseButton.LeftButton):
                if self._lcd_press_pos is not None and self._drag_pos is not None:
                    current_pos = event.globalPosition().toPoint()
                    if (
                        self._lcd_dragging
                        or (current_pos - self._lcd_press_pos).manhattanLength() >= QApplication.startDragDistance()
                    ):
                        self._lcd_dragging = True
                        self.move(current_pos - self._drag_pos)
                        return True
            if etype == QEvent.Type.MouseButtonRelease and event.button() == Qt.MouseButton.LeftButton:
                was_dragging = self._lcd_dragging
                self._lcd_press_pos = None
                self._lcd_dragging = False
                self._drag_pos = None
                if not was_dragging:
                    self.toggle_start_pause()
                return True
        return super().eventFilter(watched, event)

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        if (event.buttons() & Qt.MouseButton.LeftButton) and self._drag_pos is not None:
            self.move(event.globalPosition().toPoint() - self._drag_pos)
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = None
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def _load_stylesheet(self, theme_name: str) -> str:
        """Charge une feuille de style QSS depuis le dossier themes/."""
        if not theme_name.endswith(".qss"):
            theme_name = f"{theme_name}.qss"
        theme_path = THEMES_FOLDER / Path(theme_name).name
        try:
            return theme_path.read_text(encoding="utf-8")
        except OSError:
            print(f"Fichier de feuille de style '{theme_path.name}' introuvable ou illisible.")
            return ""

    def _apply_style(self) -> None:
        self.setStyleSheet(self._load_stylesheet(f"{self.current_theme}.qss"))
        self._sync_action_labels()

    def _sync_action_labels(self) -> None:
        if hasattr(self, "action_toggle_theme"):
            self.action_toggle_theme.setText(
                self._t("action_theme_to_light") if self.current_theme == "dark" else self._t("action_theme_to_dark")
            )
        if hasattr(self, "action_toggle_mode"):
            self.action_toggle_mode.setText(
                self._t("action_mode_to_countdown") if not self.mode_countdown else self._t("action_mode_to_chrono")
            )
        if hasattr(self, "action_always_on_top"):
            self.action_always_on_top.setChecked(self.always_on_top)
        if hasattr(self, "action_compact_mode"):
            self.action_compact_mode.setChecked(self.compact_mode)

    def _set_input_invalid(self, invalid: bool) -> None:
        if bool(self.input_time.property("invalid")) == invalid:
            return
        self.input_time.setProperty("invalid", invalid)
        style = self.input_time.style()
        style.unpolish(self.input_time)
        style.polish(self.input_time)
        self.input_time.update()

    def _init_sound(self) -> Any:
        """Charge le son de fin si disponible. N'échoue jamais."""
        if _SoundEffectClass is None:
            return None
        try:
            sound = _SoundEffectClass(self)
            # Chargement limité au fichier local attendu (pas de chemin utilisateur arbitraire).
            if BEEP_FILE.is_file():
                sound.setSource(QUrl.fromLocalFile(str(BEEP_FILE)))
                sound.setVolume(0.7)
            return sound
        except Exception:
            return None

    def _set_status(self, status_key: str, **values: object) -> None:
        """Affiche un message d'état traduit (clé + valeurs éventuelles)."""
        self._status_key = status_key
        self._status_values = values
        self.status_label.setText(self._t(status_key, **values))

    def _sync_controls(self) -> None:
        running = self.timer.isActive()
        # Autoriser la saisie uniquement à l'arrêt, avant démarrage.
        if self.mode_countdown:
            can_edit = (not running) and (not self.countdown_started)
            has_progress = self.countdown_started or self.countdown_ms > 0
        else:
            can_edit = (not running) and (self.elapsed_ms == 0)
            has_progress = self.elapsed_ms > 0

        input_valid = self._is_input_valid()
        self.input_time.setEnabled(can_edit)

        can_reset = running or has_progress or input_valid

        if hasattr(self, "action_start_pause"):
            self.action_start_pause.setText(self._t("action_pause") if running else self._t("action_start"))
            self.action_start_pause.setEnabled(True)
        if hasattr(self, "action_reset"):
            # Désactiver Réinitialiser tant que la saisie n'est pas validée (sauf compteur en cours/en pause).
            self.action_reset.setEnabled(can_reset)

    def _countdown_text_is_empty(self) -> bool:
        text = self.input_time.text()
        # Avec le masque 00:00;_ un champ vide ressemble à "__:__".
        digits = text.replace(":", "").replace("_", "").replace(" ", "").strip()
        return digits == ""

    def _is_input_valid(self) -> bool:
        parsed = self.parse_countdown()
        return parsed is not None and parsed > 0

    def _initial_language(self) -> str:
        """Langue enregistrée, sinon langue du système, sinon français."""
        try:
            saved: object = self._settings().value("language", "", type=str)
        except Exception:
            saved = ""
        if isinstance(saved, str) and saved in i18n.LANGUAGES:
            return saved
        return system_language()

    def _settings_path(self) -> Path:
        """Emplacement portable des préférences (dossier de config utilisateur)."""
        base = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppConfigLocation)
        if not base:
            return SETTINGS_FILE
        path = Path(base) / "settings.ini"
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            # Migration unique depuis l'ancien settings.ini situé à côté du script.
            if not path.is_file() and SETTINGS_FILE.is_file():
                shutil.copyfile(SETTINGS_FILE, path)
        except OSError:
            return SETTINGS_FILE
        return path

    def _settings(self) -> QSettings:
        return QSettings(str(self._settings_path()), QSettings.Format.IniFormat)

    def _load_settings(self) -> None:
        settings = self._settings()
        saved_theme = settings.value("theme", "dark", type=str)
        if saved_theme in ("dark", "light"):
            self.current_theme = saved_theme

        self.mode_countdown = bool(settings.value("mode_countdown", False, type=bool))
        self.always_on_top = bool(settings.value("always_on_top", False, type=bool))
        self.compact_mode = bool(settings.value("compact_mode", False, type=bool))
        if self.always_on_top:
            self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, True)

        self._apply_lcd_size(resize_window=False)

        geometry = settings.value("geometry")
        restored = False
        if isinstance(geometry, QByteArray) and not geometry.isEmpty():
            restored = self.restoreGeometry(geometry)

        if not restored:
            # Première exécution (ou géométrie invalide) : appliquer la taille prévue.
            self._apply_lcd_size(resize_window=True)
        elif self.compact_mode:
            # En compact, la taille dépend du contenu (saisie visible ou non) : la forcer.
            target_w, target_h = self._compact_size()
            if self.width() != target_w or self.height() != target_h:
                self.resize(target_w, target_h)
                self._ensure_on_screen()

        if self.mode_countdown:
            self._set_status("status_countdown_ready")

    def _save_settings(self) -> None:
        settings = self._settings()
        settings.setValue("theme", self.current_theme)
        settings.setValue("language", self.language)
        settings.setValue("mode_countdown", self.mode_countdown)
        settings.setValue("always_on_top", self.always_on_top)
        settings.setValue("compact_mode", self.compact_mode)
        settings.setValue("geometry", self.saveGeometry())

    def _compact_input_needed(self) -> bool:
        if self.mode_countdown:
            # Le champ est nécessaire pour démarrer / relancer le minuteur.
            return True
        # En chrono : saisie utile uniquement à l'arrêt initial (temps cible optionnel).
        return self.elapsed_ms == 0 and not self.timer.isActive()

    def _compact_size(self) -> tuple[int, int]:
        return (300, 145) if self._compact_input_needed() else (280, 82)

    def _update_compact_visibility(self) -> None:
        show_input = (not self.compact_mode) or self._compact_input_needed()
        self.input_row.setVisible(show_input)
        self.status_label.setVisible(not self.compact_mode)

    def _apply_lcd_size(self, resize_window: bool = True) -> None:
        self._update_compact_visibility()
        if self.compact_mode:
            self.lcd.setFixedSize(210, 46)
            width, height = self._compact_size()
            self.setMinimumSize(width, height)
            if resize_window:
                self.resize(width, height)
        else:
            self.lcd.setMinimumSize(0, 56)
            self.lcd.setMaximumSize(16777215, 64)
            self.setMinimumSize(420, 155)
            if resize_window:
                self.resize(440, 160)
        if hasattr(self, "size_grip"):
            self.size_grip.setVisible(not self.compact_mode)
        if resize_window:
            self._ensure_on_screen()

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        grip = getattr(self, "size_grip", None)
        if grip is not None:
            parent = grip.parentWidget()
            if parent is not None:
                grip.move(parent.width() - grip.width() - 2, parent.height() - grip.height() - 2)
            grip.raise_()

    def _ensure_on_screen(self) -> None:
        """Recale la fenêtre dans l'écran disponible après un changement de taille."""
        screen = self.screen() or QApplication.primaryScreen()
        if screen is None:
            return
        frame = self.frameGeometry()
        available = screen.availableGeometry()

        x = frame.x()
        y = frame.y()
        if frame.right() > available.right():
            x -= frame.right() - available.right()
        if frame.bottom() > available.bottom():
            y -= frame.bottom() - available.bottom()
        x = max(available.left(), min(x, available.right() - frame.width() + 1))
        y = max(available.top(), min(y, available.bottom() - frame.height() + 1))

        if x != frame.x() or y != frame.y():
            self.move(x, y)

    def toggle_compact_mode(self, checked: bool) -> None:
        self.compact_mode = bool(checked)
        self._apply_lcd_size(resize_window=True)
        self._sync_action_labels()
        self._save_settings()

    def toggle_theme(self) -> None:
        self.current_theme = "light" if self.current_theme == "dark" else "dark"
        self._apply_style()
        self._save_settings()

    def toggle_always_on_top(self, checked: bool) -> None:
        self.always_on_top = bool(checked)
        was_visible = self.isVisible()
        was_minimized = self.isMinimized()
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, self.always_on_top)
        if was_visible:
            self.show()
            if was_minimized:
                self.showMinimized()
        self._save_settings()

    # ---------------- LOGIQUE ----------------
    def toggle_mode(self) -> None:
        if self.timer.isActive():
            self.pause()
        self.mode_countdown = not self.mode_countdown
        self._sync_action_labels()
        self.reset()
        self._set_status("status_countdown_ready" if self.mode_countdown else "status_chrono_ready")
        self._save_settings()

    def toggle_start_pause(self) -> None:
        if self.timer.isActive():
            self.pause()
        else:
            self.start()

    def start(self) -> None:
        if self.timer.isActive():
            return

        if self.mode_countdown:
            if not self.countdown_started:
                parsed_ms = self.parse_countdown()
                if parsed_ms is None:
                    self._set_input_invalid(True)
                    self.input_time.setFocus()
                    self._set_status("status_invalid_format")
                    return
                if parsed_ms <= 0:
                    self._set_input_invalid(True)
                    self.input_time.setFocus()
                    self._set_status("status_must_be_positive")
                    return
                self._set_input_invalid(False)
                self.countdown_ms = parsed_ms
                self.countdown_started = True

            if self.countdown_ms <= 0:
                self._set_status("status_timer_finished")
                return

            self._countdown_origin = self.countdown_ms
            self._clock.start()
            self._set_status("status_timer_running")
        else:
            # Permet de définir un temps cible (mm:ss) en mode chrono : bip/flash à l'atteinte.
            if self.elapsed_ms == 0:
                if not self._countdown_text_is_empty():
                    parsed_ms = self.parse_countdown()
                    if parsed_ms is None:
                        self._set_input_invalid(True)
                        self.input_time.setFocus()
                        self._set_status("status_invalid_format")
                        return
                    self._set_input_invalid(False)
                    self.chrono_target_ms = parsed_ms if parsed_ms > 0 else None
                    self.lcd.display(self._format_ms(self.elapsed_ms))
                else:
                    self.chrono_target_ms = None

            self._elapsed_origin = self.elapsed_ms
            self._clock.start()
            self._set_status(
                "status_chrono_running_target"
                if self.chrono_target_ms is not None and self.elapsed_ms < self.chrono_target_ms
                else "status_chrono_running"
            )

        self.timer.start()
        self._sync_controls()
        self._apply_lcd_size(resize_window=self.compact_mode)

    def pause(self) -> None:
        if not self.timer.isActive():
            return
        self.update_time()  # Fige l'état exact au moment de la pause.
        self.timer.stop()
        self._set_status("status_paused")
        self._sync_controls()
        self._apply_lcd_size(resize_window=self.compact_mode)

    def reset(self) -> None:
        had_progress = (
            self.timer.isActive()
            or self.elapsed_ms > 0
            or self.countdown_started
            or self.countdown_ms > 0
        )
        self.timer.stop()
        self.elapsed_ms = 0
        self.countdown_ms = 0
        self.chrono_target_ms = None
        self.countdown_started = False
        self._elapsed_origin = 0
        self._countdown_origin = 0
        self.lcd.display("00:00.00")
        self.input_time.clear()
        self._set_input_invalid(False)
        if self.mode_countdown:
            self._set_status("status_countdown_reset" if had_progress else "status_countdown_ready")
        else:
            self._set_status("status_chrono_reset" if had_progress else "status_ready")
        self._apply_lcd_size(resize_window=self.compact_mode)
        self._sync_controls()
        if self.input_time.isVisible() and self.input_time.isEnabled():
            self.input_time.setFocus()

    def _finish_run(self, status_key: str, display_text: str, **values: object) -> None:
        self.timer.stop()
        self.lcd.display(display_text)
        self._set_status(status_key, **values)
        self._play_sound_safe()
        self.flash()
        self._sync_controls()

    def update_time(self) -> None:
        if self.mode_countdown:
            elapsed = max(0, self._clock.elapsed())
            remaining = self._countdown_origin - elapsed
            self.countdown_ms = remaining if remaining > 0 else 0
            if self.countdown_ms == 0:
                self.countdown_started = False
                self._finish_run("status_time_up", "00:00.00")
                return
            ms = self.countdown_ms
        else:
            elapsed = max(0, self._clock.elapsed())
            self.elapsed_ms = self._elapsed_origin + elapsed
            ms = self.elapsed_ms

            # Objectif en mode chrono : son + flash à l'atteinte du temps saisi, puis arrêt.
            if self.chrono_target_ms is not None and self.elapsed_ms >= self.chrono_target_ms:
                target = self.chrono_target_ms
                self.elapsed_ms = target
                self._elapsed_origin = target
                self.chrono_target_ms = None
                self._finish_run("status_target_reached", self._format_ms(self.elapsed_ms))
                return

            # Limite d'affichage : arrêt propre à 99:59:59 (8 digits).
            if self.elapsed_ms >= MAX_DISPLAY_MS:
                self.elapsed_ms = MAX_DISPLAY_MS
                self._elapsed_origin = MAX_DISPLAY_MS
                self._finish_run(
                    "status_max_duration",
                    self._format_ms(self.elapsed_ms),
                    limit=self._format_ms(MAX_DISPLAY_MS),
                )
                return

        self.lcd.display(self._format_ms(ms))

    @staticmethod
    def _format_ms(ms: int) -> str:
        ms = max(0, int(ms))
        minutes = ms // 60000
        seconds = (ms % 60000) // 1000
        centiseconds = (ms % 1000) // 10

        if minutes <= MAX_MINUTES:
            return f"{minutes:02d}:{seconds:02d}.{centiseconds:02d}"

        # Au-delà de 99 minutes, bascule vers hh:mm:ss (8 caractères sur le LCD).
        hours = minutes // 60
        remaining_minutes = minutes % 60
        if hours > MAX_MINUTES:
            hours, remaining_minutes, seconds = MAX_MINUTES, MAX_SECONDS, MAX_SECONDS
        return f"{hours:02d}:{remaining_minutes:02d}:{seconds:02d}"

    # ---------------- ANIMATION / SON ----------------
    def flash(self) -> None:
        try:
            self.flash_anim.stop()
            self.flash_anim.setStartValue(self.windowOpacity())
            self.flash_anim.setKeyValueAt(0.5, 0.35)
            self.flash_anim.setEndValue(1.0)
            self.flash_anim.start()
        except Exception:
            self.setWindowOpacity(1.0)

    def _play_sound_safe(self) -> None:
        sound = self.sound
        if sound is not None:
            try:
                source = sound.source()
                if source.isValid():
                    sound.play()
                    return
            except Exception:
                # Le son est un bonus : ne jamais bloquer l'application.
                pass
        # Repli : bip système si le fichier audio personnalisé est absent/indisponible.
        try:
            QApplication.beep()
        except Exception:
            pass

    # ---------------- SAISIE ----------------
    def parse_countdown(self) -> int | None:
        """Retourne une durée en ms, ou None si la saisie est invalide."""
        text = self.input_time.text().strip()
        match = re.fullmatch(r"(\d{1,2}):([0-5]\d)", text)
        if not match:
            return None
        minutes = int(match.group(1))
        seconds = int(match.group(2))
        if minutes > MAX_MINUTES:
            return None
        return (minutes * 60 + seconds) * 1000

    def on_countdown_text_changed(self, _text: str) -> None:
        if self.input_time.isEnabled():
            self._set_input_invalid(False)
        self._sync_controls()

    # ---------- Fermeture ----------
    def closeEvent(self, event: QCloseEvent) -> None:
        if self.timer.isActive():
            response = QMessageBox.warning(
                self,
                self._t("dialog_quit_title"),
                self._t("dialog_quit_text"),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if response != QMessageBox.StandardButton.Yes:
                event.ignore()
                return

        try:
            self.timer.stop()
            if self.sound is not None:
                self.sound.stop()
            self._save_settings()
        finally:
            event.accept()


def system_language() -> str:
    """Langue de l'interface déduite de la locale du système (français par défaut)."""
    try:
        return i18n.language_from_locale(QLocale.system().name())
    except Exception:
        return i18n.DEFAULT_LANGUAGE


def load_app_icon() -> QIcon:
    """Icône de l'application (PNG embarqué, présent aussi dans l'exécutable)."""
    try:
        if ICON_FILE.is_file():
            return QIcon(str(ICON_FILE))
    except Exception:
        pass
    return QIcon()


def configure_application(app: QApplication) -> None:
    # Nom stable (dossier de préférences) : la langue ne le modifie pas.
    app.setApplicationName(APP_NAME)
    app.setOrganizationName(ORG_NAME)
    app.setApplicationVersion(APP_VERSION)
    app.setWindowIcon(load_app_icon())
    # Comportement cohérent entre plateformes.
    app.setQuitOnLastWindowClosed(True)


def main() -> int:
    app = QApplication(sys.argv)
    configure_application(app)
    window = ChronoFutur()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
