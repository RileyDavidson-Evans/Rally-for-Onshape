"""Light/dark theming for Rally widgets.

In ``auto`` mode Rally follows FreeCAD's active theme by checking how light the
application palette's window color is. Styles only Rally's own widgets and
never touches FreeCAD's global stylesheet.
"""

from . import settings
from .qt import QtGui, QtWidgets

DARK = {
    "surface": "rgba(15, 23, 42, 0.88)",
    "border": "rgba(255, 255, 255, 0.12)",
    "text": "#e2e8f0",
    "muted": "rgba(226, 232, 240, 0.45)",
    "hover": "rgba(255, 255, 255, 0.10)",
    "pressed": "rgba(255, 255, 255, 0.18)",
    "checked": "rgba(56, 189, 248, 0.28)",
    "accent": "#38bdf8",
    "separator": "rgba(255, 255, 255, 0.14)",
}

LIGHT = {
    "surface": "rgba(255, 255, 255, 0.92)",
    "border": "rgba(15, 23, 42, 0.14)",
    "text": "#0f172a",
    "muted": "rgba(15, 23, 42, 0.40)",
    "hover": "rgba(15, 23, 42, 0.07)",
    "pressed": "rgba(15, 23, 42, 0.14)",
    "checked": "rgba(2, 132, 199, 0.18)",
    "accent": "#0284c7",
    "separator": "rgba(15, 23, 42, 0.12)",
}


def freecad_is_dark():
    app = QtWidgets.QApplication.instance()
    if app is None:
        return False
    window = app.palette().color(QtGui.QPalette.ColorRole.Window)
    return window.lightness() < 128


def resolved_mode():
    mode = settings.theme_mode()
    if mode == settings.THEME_AUTO:
        return settings.THEME_DARK if freecad_is_dark() else settings.THEME_LIGHT
    return mode


def tokens(mode=None):
    return DARK if (mode or resolved_mode()) == settings.THEME_DARK else LIGHT


def toolbar_stylesheet(mode=None):
    t = tokens(mode)
    radius = max(8, settings.button_size() // 4)
    return f"""
    #RallyToolbar {{
        background: {t['surface']};
        border: 1px solid {t['border']};
        border-radius: {radius + 4}px;
    }}
    #RallyToolbar QToolButton {{
        background: transparent;
        border: none;
        border-radius: {radius}px;
        color: {t['text']};
    }}
    #RallyToolbar QToolButton:hover {{ background: {t['hover']}; }}
    #RallyToolbar QToolButton:pressed {{ background: {t['pressed']}; }}
    #RallyToolbar QToolButton:checked {{
        background: {t['checked']};
        border: 1px solid {t['accent']};
    }}
    #RallyToolbar QToolButton:disabled {{ color: {t['muted']}; }}
    #RallyDragHandle {{ color: {t['muted']}; }}
    #RallySeparator {{ background: {t['separator']}; }}
    """
