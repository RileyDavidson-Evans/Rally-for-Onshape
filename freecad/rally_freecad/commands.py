"""Looks up FreeCAD commands and their QActions so Rally buttons share them.

Reusing FreeCAD's own QAction means icon, tooltip, shortcut, enabled and
checked state all stay in sync with the native toolbars for free.
"""

import FreeCADGui as Gui


def get_action(name):
    """The QAction for a command, or None if it isn't registered/loaded."""
    cmd = Gui.Command.get(name)
    if cmd is None:
        return None
    try:
        actions = cmd.getAction()
    except Exception:
        return None
    if not actions:
        return None
    for action in actions:
        if not action.icon().isNull():
            return action
    return actions[0]


def get_info(name):
    """Menu text and tooltip for a command, or None."""
    cmd = Gui.Command.get(name)
    if cmd is None:
        return None
    try:
        info = cmd.getInfo()
    except Exception:
        return None
    menu = (info.get("menuText") or name).replace("&", "")
    return {"name": name, "menuText": menu, "toolTip": info.get("toolTip", "")}


def available_commands():
    """All registered command names, sorted."""
    return sorted(Gui.listCommands())


def run(name):
    Gui.runCommand(name)
