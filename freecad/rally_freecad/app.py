"""Owns Rally's features and wires them into FreeCAD's menus."""

import os

import FreeCAD as App
import FreeCADGui as Gui

from . import settings
from .qt import QtCore

ICON = os.path.join(os.path.dirname(os.path.dirname(__file__)), "Resources", "icons", "rally.svg")

_state = {"toolbar": None, "sidebar": None, "numpad": None, "radial": None}


def _host():
    from .toolbar import find_host

    return find_host()


# -- floating toolbar ----------------------------------------------------------

def start_toolbar():
    if _state["toolbar"] is not None:
        return
    from .toolbar import FloatingToolbar

    host = _host()
    if host is None:
        App.Console.PrintWarning("Rally: could not find the 3D view area.\n")
        return
    toolbar = FloatingToolbar(host)
    toolbar.settings_requested.connect(open_settings)
    toolbar.start()
    _state["toolbar"] = toolbar


def stop_toolbar():
    if _state["toolbar"] is not None:
        _state["toolbar"].shutdown()
        _state["toolbar"] = None


def toggle_toolbar():
    enabled = not settings.is_enabled()
    settings.set_enabled(enabled)
    start_toolbar() if enabled else stop_toolbar()


# -- pen sidebar ----------------------------------------------------------------

def start_sidebar():
    if _state["sidebar"] is not None:
        return
    from .sidebar import PenSidebar

    sidebar = PenSidebar()
    sidebar.panel.settings_requested.connect(open_settings)
    sidebar.closed_by_user.connect(lambda: QtCore.QTimer.singleShot(0, stop_sidebar))
    sidebar.start()
    _state["sidebar"] = sidebar


def stop_sidebar():
    if _state["sidebar"] is not None:
        _state["sidebar"].shutdown()
        _state["sidebar"] = None


def toggle_sidebar():
    enabled = _state["sidebar"] is None
    settings.set_sidebar_enabled(enabled)
    start_sidebar() if enabled else stop_sidebar()


# -- numpad and radial menu (always installed; they check settings live) -------

def start_watchers():
    if _state["numpad"] is None:
        from .numpad import NumpadController

        _state["numpad"] = NumpadController(Gui.getMainWindow())
    host = _host()
    if _state["radial"] is None and host is not None:
        from .radial import RadialController

        _state["radial"] = RadialController(host)


# -- everything -------------------------------------------------------------------

def start_all():
    from . import apply_app_theme

    apply_app_theme.apply()
    start_watchers()
    if settings.is_enabled():
        start_toolbar()
    if settings.sidebar_enabled():
        start_sidebar()


def open_settings():
    from .settings_dialog import SettingsDialog

    dialog = SettingsDialog()
    run_dialog = getattr(dialog, "exec", None) or dialog.exec_  # PySide2 fallback
    if not run_dialog():
        return
    from . import apply_app_theme

    apply_app_theme.apply()
    toolbar, sidebar = _state["toolbar"], _state["sidebar"]
    if toolbar is not None:
        toolbar.apply_theme()
        toolbar.rebuild()
    if settings.sidebar_enabled() and sidebar is None:
        start_sidebar()
    elif not settings.sidebar_enabled() and sidebar is not None:
        stop_sidebar()
    elif sidebar is not None:
        sidebar.panel.apply_theme()
        sidebar.panel.rebuild()
    for key in ("numpad", "radial"):
        if _state[key] is not None:
            _state[key].refresh_theme()


# -- FreeCAD commands -------------------------------------------------------------

class _Command:
    def __init__(self, menu_text, tooltip, action):
        self._menu_text = menu_text
        self._tooltip = tooltip
        self._action = action

    def GetResources(self):
        return {"Pixmap": ICON, "MenuText": self._menu_text, "ToolTip": self._tooltip}

    def Activated(self):
        self._action()

    def IsActive(self):
        return True


class _MenuManipulator:
    """Adds Rally items to the Tools menu in every workbench."""

    def modifyMenuBar(self):
        # "insert" places each item before Std_DlgCustomize (Tools > Customize…).
        return [
            {"insert": "Rally_Toggle", "menuItem": "Std_DlgCustomize"},
            {"insert": "Rally_ToggleSidebar", "menuItem": "Std_DlgCustomize"},
            {"insert": "Rally_Settings", "menuItem": "Std_DlgCustomize"},
        ]


def register():
    Gui.addCommand(
        "Rally_Toggle",
        _Command("Rally toolbar", "Show or hide the Rally floating toolbar", toggle_toolbar),
    )
    Gui.addCommand(
        "Rally_ToggleSidebar",
        _Command("Rally pen sidebar", "Show or hide the Rally pen sidebar", toggle_sidebar),
    )
    Gui.addCommand(
        "Rally_Settings",
        _Command("Rally settings…", "Theme, features and quick actions for Rally", open_settings),
    )
    if hasattr(Gui, "addWorkbenchManipulator"):
        Gui.addWorkbenchManipulator(_MenuManipulator())

    # Wait until the main window and MDI area exist.
    QtCore.QTimer.singleShot(1500, start_all)

    from . import updater

    updater.start_background_update()
