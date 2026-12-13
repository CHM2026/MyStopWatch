"""Traductions de l'interface de MyStopWatch (français, anglais, arabe).

Module volontairement sans dépendance à Qt : il peut être testé seul et sert
de source unique pour tous les textes affichés par l'application.
"""

from __future__ import annotations

from typing import Final

LANGUAGES: Final[tuple[str, ...]] = ("fr", "en", "ar")
DEFAULT_LANGUAGE: Final[str] = "fr"

# Nom de chaque langue, toujours écrit dans cette langue (convention d'usage).
LANGUAGE_NAMES: Final[dict[str, str]] = {
    "fr": "Français",
    "en": "English",
    "ar": "العربية",
}

# Langues écrites de droite à gauche.
RTL_LANGUAGES: Final[frozenset[str]] = frozenset({"ar"})

TRANSLATIONS: Final[dict[str, dict[str, str]]] = {
    "fr": {
        "app_title": "Chronomètre",
        "lcd_tooltip": "Cliquer pour démarrer ou mettre en pause",
        "input_label": "Temps (mm:ss) :",
        "input_placeholder": "ex : 01:30",
        "menu_tooltip": "Menu",
        "grip_tooltip": "Redimensionner",
        "action_start": "Démarrer",
        "action_pause": "Pause",
        "action_reset": "Réinitialiser",
        "action_mode_to_countdown": "Passer en mode compte à rebours",
        "action_mode_to_chrono": "Passer en mode chronomètre",
        "action_theme_to_light": "Passer en thème clair",
        "action_theme_to_dark": "Passer en thème sombre",
        "action_always_on_top": "Toujours visible",
        "action_compact": "Mode compact",
        "action_minimize": "Réduire",
        "action_quit": "Quitter",
        "action_language": "Langue",
        "status_ready": "Prêt.",
        "status_countdown_ready": "Mode minuteur : entrez un temps puis Démarrer.",
        "status_chrono_ready": "Mode chronomètre : entrez un temps cible (optionnel) puis Démarrer.",
        "status_invalid_format": "Format invalide. Utilisez mm:ss (ex. 01:30).",
        "status_must_be_positive": "Le temps doit être supérieur à 00:00.",
        "status_timer_finished": "Minuteur terminé. Réinitialisez ou entrez un nouveau temps.",
        "status_timer_running": "Minuteur en cours...",
        "status_chrono_running_target": "Chronomètre en cours (bip à l'objectif)...",
        "status_chrono_running": "Chronomètre en cours...",
        "status_paused": "En pause.",
        "status_countdown_reset": "Minuteur réinitialisé.",
        "status_chrono_reset": "Chronomètre réinitialisé.",
        "status_time_up": "Temps écoulé !",
        "status_target_reached": "Objectif atteint !",
        "status_max_duration": "Durée maximale atteinte ({limit}).",
        "dialog_quit_title": "Quitter l'application",
        "dialog_quit_text": "Un compteur est en cours. Voulez-vous vraiment quitter ?",
    },
    "en": {
        "app_title": "Stopwatch",
        "lcd_tooltip": "Click to start or pause",
        "input_label": "Time (mm:ss):",
        "input_placeholder": "e.g. 01:30",
        "menu_tooltip": "Menu",
        "grip_tooltip": "Resize",
        "action_start": "Start",
        "action_pause": "Pause",
        "action_reset": "Reset",
        "action_mode_to_countdown": "Switch to countdown mode",
        "action_mode_to_chrono": "Switch to stopwatch mode",
        "action_theme_to_light": "Switch to light theme",
        "action_theme_to_dark": "Switch to dark theme",
        "action_always_on_top": "Always on top",
        "action_compact": "Compact mode",
        "action_minimize": "Minimize",
        "action_quit": "Quit",
        "action_language": "Language",
        "status_ready": "Ready.",
        "status_countdown_ready": "Timer mode: enter a time, then Start.",
        "status_chrono_ready": "Stopwatch mode: enter an optional target time, then Start.",
        "status_invalid_format": "Invalid format. Use mm:ss (e.g. 01:30).",
        "status_must_be_positive": "The time must be greater than 00:00.",
        "status_timer_finished": "Timer finished. Reset or enter a new time.",
        "status_timer_running": "Timer running...",
        "status_chrono_running_target": "Stopwatch running (beep at target)...",
        "status_chrono_running": "Stopwatch running...",
        "status_paused": "Paused.",
        "status_countdown_reset": "Timer reset.",
        "status_chrono_reset": "Stopwatch reset.",
        "status_time_up": "Time's up!",
        "status_target_reached": "Target reached!",
        "status_max_duration": "Maximum duration reached ({limit}).",
        "dialog_quit_title": "Quit application",
        "dialog_quit_text": "A counter is still running. Do you really want to quit?",
    },
    "ar": {
        "app_title": "ساعة الإيقاف",
        "lcd_tooltip": "انقر للبدء أو الإيقاف المؤقت",
        "input_label": "الوقت (mm:ss)",
        "input_placeholder": "مثال: 01:30",
        "menu_tooltip": "القائمة",
        "grip_tooltip": "تغيير الحجم",
        "action_start": "بدء",
        "action_pause": "إيقاف مؤقت",
        "action_reset": "إعادة الضبط",
        "action_mode_to_countdown": "التبديل إلى وضع العد التنازلي",
        "action_mode_to_chrono": "التبديل إلى وضع ساعة الإيقاف",
        "action_theme_to_light": "التبديل إلى الثيم الفاتح",
        "action_theme_to_dark": "التبديل إلى الثيم الداكن",
        "action_always_on_top": "دائمًا في المقدمة",
        "action_compact": "الوضع المدمج",
        "action_minimize": "تصغير",
        "action_quit": "خروج",
        "action_language": "اللغة",
        "status_ready": "جاهز.",
        "status_countdown_ready": "وضع المؤقت: أدخل وقتًا ثم اضغط بدء.",
        "status_chrono_ready": "وضع ساعة الإيقاف: أدخل وقتًا مستهدفًا (اختياري) ثم اضغط بدء.",
        "status_invalid_format": "صيغة غير صالحة. استخدم mm:ss (مثال 01:30).",
        "status_must_be_positive": "يجب أن يكون الوقت أكبر من 00:00.",
        "status_timer_finished": "انتهى المؤقت. أعد الضبط أو أدخل وقتًا جديدًا.",
        "status_timer_running": "المؤقت يعمل...",
        "status_chrono_running_target": "ساعة الإيقاف تعمل (تنبيه عند الهدف)...",
        "status_chrono_running": "ساعة الإيقاف تعمل...",
        "status_paused": "متوقف مؤقتًا.",
        "status_countdown_reset": "تمت إعادة ضبط المؤقت.",
        "status_chrono_reset": "تمت إعادة ضبط ساعة الإيقاف.",
        "status_time_up": "انتهى الوقت!",
        "status_target_reached": "تم بلوغ الهدف!",
        "status_max_duration": "تم بلوغ المدة القصوى ({limit}).",
        "dialog_quit_title": "الخروج من التطبيق",
        "dialog_quit_text": "لا يزال أحد العدّادات يعمل. هل تريد الخروج فعلًا؟",
    },
}


def normalize_language(code: str | None) -> str:
    """Retourne une langue supportée à partir d'un code court ou d'un nom de locale."""
    if not code:
        return DEFAULT_LANGUAGE
    short = code.replace("-", "_").split("_")[0].strip().lower()
    return short if short in LANGUAGES else DEFAULT_LANGUAGE


def language_from_locale(locale_name: str | None) -> str:
    """Déduit la langue de l'interface depuis une locale Qt (ex. ``fr_FR``)."""
    return normalize_language(locale_name)


def is_rtl(language: str) -> bool:
    """Indique si la langue s'écrit de droite à gauche."""
    return normalize_language(language) in RTL_LANGUAGES


def translate(language: str, key: str, **values: object) -> str:
    """Traduit ``key`` dans ``language``.

    Une clé absente est renvoyée telle quelle : l'application reste utilisable
    même si une traduction manque.
    """
    language = normalize_language(language)
    text = TRANSLATIONS.get(language, {}).get(key)
    if text is None:
        text = TRANSLATIONS[DEFAULT_LANGUAGE].get(key, key)
    if values:
        try:
            text = text.format(**values)
        except (KeyError, IndexError, ValueError):
            pass
    return text
