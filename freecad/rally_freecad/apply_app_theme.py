"""Applies or removes the full-app Rally theme at runtime.

On by default ("auto"): picks Rally Dark or Light to match FreeCAD's palette.
The first time it's applied it also sets a matching 3D-view gradient.
"""

import FreeCAD as App

from . import settings
from .app_theme import render
from .qt import QtWidgets
from .theme import freecad_is_dark

_original = {"stylesheet": None}

# Top/bottom gradient for the 3D view, as FreeCAD packed 0xRRGGBBAA colours.
_VIEW_GRADIENT = {
    "dark": (0x27272A00, 0x09090B00),
    "light": (0xFAFAFA00, 0xE4E4E700),
}


def effective_choice():
    """'dark', 'light' or 'freecad'."""
    choice = settings.app_theme()
    if choice == settings.APP_THEME_AUTO:
        if _original["stylesheet"] is not None:
            return _original["mode"]  # palette is unchanged by our stylesheet
        return "dark" if freecad_is_dark() else "light"
    return choice


def _apply_view_background(mode):
    """Set the 3D background gradient once, so users can still change it later."""
    if settings.view_background_applied():
        return
    top, bottom = _VIEW_GRADIENT[mode]
    view = App.ParamGet("User parameter:BaseApp/Preferences/View")
    view.SetBool("Simple", False)
    view.SetBool("Gradient", True)
    view.SetBool("UseBackgroundColorMid", False)
    view.SetUnsigned("BackgroundColor2", top)
    view.SetUnsigned("BackgroundColor3", bottom)
    settings.set_view_background_applied(True)


def apply():
    app = QtWidgets.QApplication.instance()
    mode = effective_choice()
    if mode == settings.APP_THEME_FREECAD:
        if _original["stylesheet"] is not None:
            app.setStyleSheet(_original["stylesheet"])
            _original["stylesheet"] = None
        return
    if _original["stylesheet"] is None:
        _original["stylesheet"] = app.styleSheet()
        _original["mode"] = "dark" if freecad_is_dark() else "light"
    app.setStyleSheet(render(mode))
    try:
        _apply_view_background(mode)
    except Exception as exc:
        App.Console.PrintLog(f"Rally: could not set 3D background: {exc}\n")
