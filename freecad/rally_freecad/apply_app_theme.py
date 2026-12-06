"""Applies or removes the full-app Rally theme at runtime."""

from . import settings
from .app_theme import render
from .qt import QtWidgets

_original = {"stylesheet": None}


def apply():
    """Apply the theme chosen in Rally settings (no-op for 'FreeCAD default')."""
    app = QtWidgets.QApplication.instance()
    choice = settings.app_theme()
    if choice == settings.APP_THEME_FREECAD:
        if _original["stylesheet"] is not None:
            app.setStyleSheet(_original["stylesheet"])
            _original["stylesheet"] = None
        return
    if _original["stylesheet"] is None:
        _original["stylesheet"] = app.styleSheet()
    app.setStyleSheet(render(choice))
