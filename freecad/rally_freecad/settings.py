"""Persistent settings stored in FreeCAD's parameter tree.

Location: User parameter:BaseApp/Preferences/Mod/Rally
"""

import FreeCAD as App

from .defaults import DEFAULT_ACTIONS, FALLBACK

_PARAM_PATH = "User parameter:BaseApp/Preferences/Mod/Rally"

THEME_AUTO = "auto"
THEME_DARK = "dark"
THEME_LIGHT = "light"
THEMES = (THEME_AUTO, THEME_DARK, THEME_LIGHT)

BUTTON_SIZES = {"Compact": 32, "Comfortable": 44, "Touch": 56}
DEFAULT_BUTTON_SIZE = "Comfortable"


def _params():
    return App.ParamGet(_PARAM_PATH)


def is_enabled():
    return _params().GetBool("Enabled", True)


def set_enabled(value):
    _params().SetBool("Enabled", bool(value))


def theme_mode():
    mode = _params().GetString("Theme", THEME_AUTO)
    return mode if mode in THEMES else THEME_AUTO


def set_theme_mode(mode):
    _params().SetString("Theme", mode if mode in THEMES else THEME_AUTO)


def button_size_name():
    name = _params().GetString("ButtonSize", DEFAULT_BUTTON_SIZE)
    return name if name in BUTTON_SIZES else DEFAULT_BUTTON_SIZE


def button_size():
    return BUTTON_SIZES[button_size_name()]


def set_button_size_name(name):
    _params().SetString("ButtonSize", name if name in BUTTON_SIZES else DEFAULT_BUTTON_SIZE)


def is_vertical():
    return _params().GetBool("Vertical", False)


def set_vertical(value):
    _params().SetBool("Vertical", bool(value))


def position():
    """Saved top-left position relative to the 3D area, or None."""
    p = _params()
    if not p.GetBool("HasPosition", False):
        return None
    return p.GetInt("PosX", 0), p.GetInt("PosY", 0)


def set_position(x, y):
    p = _params()
    p.SetBool("HasPosition", True)
    p.SetInt("PosX", int(x))
    p.SetInt("PosY", int(y))


def _actions_group():
    return _params().GetGroup("Actions")


def actions_for(context):
    """Command names configured for a context, falling back to defaults."""
    stored = _actions_group().GetString(context, "")
    if stored:
        return [c for c in stored.split(",") if c]
    if context in DEFAULT_ACTIONS:
        return list(DEFAULT_ACTIONS[context])
    return list(DEFAULT_ACTIONS[FALLBACK])


def set_actions_for(context, commands):
    _actions_group().SetString(context, ",".join(commands))


def reset_actions_for(context):
    _actions_group().RemString(context)
