"""Owns the toolbar's lifetime and wires Rally into FreeCAD's menus."""

import os

import FreeCAD as App
import FreeCADGui as Gui

from . import settings
from .qt import QtCore

ICON = os.path.join(os.path.dirname(os.path.dirname(__file__)), "Resources", "icons", "rally.svg")

_toolbar = None


def start():
    global _toolbar
    if _toolbar is not None:
        return
    from .toolbar import FloatingToolbar, find_host

    host = find_host()
    if host is None:
        App.Console.PrintWarning("Rally: could not find the 3D view area.\n")
        return
    _toolbar = FloatingToolbar(host)
    _toolbar.settings_requested.connect(open_settings)
    _toolbar.start()


def stop():
    global _toolbar
    if _toolbar is not None:
        _toolbar.shutdown()
        _toolbar = None


def toggle():
    enabled = not settings.is_enabled()
    settings.set_enabled(enabled)
    start() if enabled else stop()


def open_settings():
    from .settings_dialog import SettingsDialog

    dialog = SettingsDialog()
    run_dialog = getattr(dialog, "exec", None) or dialog.exec_  # PySide2 fallback
    if run_dialog():
        if _toolbar is not None:
            _toolbar.apply_theme()
            _toolbar.rebuild()


class _ToggleCommand:
    def GetResources(self):
        return {
            "Pixmap": ICON,
            "MenuText": "Rally toolbar",
            "ToolTip": "Show or hide the Rally floating toolbar",
        }

    def Activated(self):
        toggle()

    def IsActive(self):
        return True


class _SettingsCommand:
    def GetResources(self):
        return {
            "Pixmap": ICON,
            "MenuText": "Rally settings…",
            "ToolTip": "Theme, button size and quick actions for Rally",
        }

    def Activated(self):
        open_settings()

    def IsActive(self):
        return True


class _MenuManipulator:
    """Adds a Rally submenu to the Tools menu in every workbench."""

    def modifyMenuBar(self):
        # "insert" places each item before Std_DlgCustomize (Tools > Customize…).
        return [
            {"insert": "Rally_Toggle", "menuItem": "Std_DlgCustomize"},
            {"insert": "Rally_Settings", "menuItem": "Std_DlgCustomize"},
        ]


def register():
    Gui.addCommand("Rally_Toggle", _ToggleCommand())
    Gui.addCommand("Rally_Settings", _SettingsCommand())
    if hasattr(Gui, "addWorkbenchManipulator"):
        Gui.addWorkbenchManipulator(_MenuManipulator())

    if settings.is_enabled():
        # Wait until the main window and MDI area exist.
        QtCore.QTimer.singleShot(1500, start)
