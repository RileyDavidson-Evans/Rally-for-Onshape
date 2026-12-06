"""Light/dark theming for Rally widgets.

In ``auto`` mode Rally follows FreeCAD's active theme by checking how light the
application palette's window color is. Styles only Rally's own widgets and
never touches FreeCAD's global stylesheet.
"""

from . import settings
from .qt import QtCore, QtGui, QtWidgets

DARK = {
    "surface": "rgba(15, 23, 42, 0.88)",
    "surface_solid": "#0f172a",
    "key": "rgba(255, 255, 255, 0.06)",
    "border": "rgba(255, 255, 255, 0.12)",
    "text": "#e2e8f0",
    "muted": "rgba(226, 232, 240, 0.45)",
    "hover": "rgba(255, 255, 255, 0.10)",
    "pressed": "rgba(255, 255, 255, 0.18)",
    "checked": "rgba(56, 189, 248, 0.28)",
    "accent": "#38bdf8",
    "accent_text": "#0f172a",
    "separator": "rgba(255, 255, 255, 0.14)",
}

LIGHT = {
    "surface": "rgba(255, 255, 255, 0.92)",
    "surface_solid": "#ffffff",
    "key": "rgba(15, 23, 42, 0.05)",
    "border": "rgba(15, 23, 42, 0.14)",
    "text": "#0f172a",
    "muted": "rgba(15, 23, 42, 0.40)",
    "hover": "rgba(15, 23, 42, 0.07)",
    "pressed": "rgba(15, 23, 42, 0.14)",
    "checked": "rgba(2, 132, 199, 0.18)",
    "accent": "#0284c7",
    "accent_text": "#ffffff",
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
        app_theme = settings.app_theme()
        if app_theme in (settings.THEME_DARK, settings.THEME_LIGHT):
            return app_theme  # Rally app theme is on; the palette doesn't reflect it
        # "auto" app theme and FreeCAD's own theme both follow the palette.

        return settings.THEME_DARK if freecad_is_dark() else settings.THEME_LIGHT
    return mode


def tokens(mode=None):
    return DARK if (mode or resolved_mode()) == settings.THEME_DARK else LIGHT


def panel_stylesheet(object_name, mode=None, solid=False):
    """Stylesheet for a Rally panel identified by its Qt object name."""
    t = tokens(mode)
    radius = max(8, settings.button_size() // 4)
    surface = t["surface_solid"] if solid else t["surface"]
    root = f"#{object_name}"
    return f"""
    {root} {{
        background: {surface};
        border: 1px solid {t['border']};
        border-radius: {radius + 4}px;
        color: {t['text']};
    }}
    {root} QWidget {{ background: transparent; }}
    {root} QLabel {{ color: {t['text']}; background: transparent; border: none; }}
    {root} QToolButton, {root} QPushButton {{
        background: transparent;
        border: none;
        border-radius: {radius}px;
        color: {t['text']};
    }}
    {root} QToolButton:hover, {root} QPushButton:hover {{ background: {t['hover']}; }}
    {root} QToolButton:pressed, {root} QPushButton:pressed {{ background: {t['pressed']}; }}
    {root} QToolButton:checked, {root} QPushButton:checked {{
        background: {t['checked']};
        border: 1px solid {t['accent']};
    }}
    {root} QToolButton:disabled, {root} QPushButton:disabled {{ color: {t['muted']}; }}
    {root} QPushButton[rallyRole="key"] {{ background: {t['key']}; }}
    {root} QPushButton[rallyRole="key"]:hover {{ background: {t['hover']}; }}
    {root} QPushButton[rallyRole="primary"] {{
        background: {t['accent']};
        color: {t['accent_text']};
        font-weight: 600;
    }}
    {root} QScrollArea, {root} QScrollArea > QWidget > QWidget {{ background: transparent; border: none; }}
    {root} #RallyDragHandle {{ color: {t['muted']}; }}
    {root} #RallySeparator {{ background: {t['separator']}; border: none; }}
    """


class ThemedPanel:
    """Mixin: applies the Rally stylesheet and follows FreeCAD theme changes.

    Subclasses must be QWidgets, set an object name, and call
    ``apply_theme()`` once. Override ``SOLID`` for opaque panels.
    """

    SOLID = False
    _rally_mode = None

    def apply_theme(self):
        self._rally_mode = resolved_mode()
        self.setStyleSheet(panel_stylesheet(self.objectName(), self._rally_mode, self.SOLID))

    def changeEvent(self, event):
        if event.type() == QtCore.QEvent.Type.PaletteChange:
            if self._rally_mode is not None and resolved_mode() != self._rally_mode:
                self.apply_theme()
        super().changeEvent(event)
