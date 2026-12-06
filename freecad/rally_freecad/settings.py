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


# -- Floating numpad ---------------------------------------------------------

NUMPAD_AUTO = "auto"      # only on touchscreen devices
NUMPAD_ALWAYS = "always"
NUMPAD_OFF = "off"
NUMPAD_MODES = (NUMPAD_AUTO, NUMPAD_ALWAYS, NUMPAD_OFF)


def numpad_mode():
    mode = _params().GetString("NumpadMode", NUMPAD_AUTO)
    return mode if mode in NUMPAD_MODES else NUMPAD_AUTO


def set_numpad_mode(mode):
    _params().SetString("NumpadMode", mode if mode in NUMPAD_MODES else NUMPAD_AUTO)


# -- Radial selection menu ---------------------------------------------------

def radial_enabled():
    return _params().GetBool("RadialEnabled", True)


def set_radial_enabled(value):
    _params().SetBool("RadialEnabled", bool(value))


# -- Pen sidebar -------------------------------------------------------------

def sidebar_enabled():
    """Defaults to on for touchscreen devices, off otherwise."""
    p = _params()
    if p.GetBool("HasSidebarEnabled", False):
        return p.GetBool("SidebarEnabled", False)
    from .touch import has_touchscreen

    return has_touchscreen()


def set_sidebar_enabled(value):
    p = _params()
    p.SetBool("HasSidebarEnabled", True)
    p.SetBool("SidebarEnabled", bool(value))


def sidebar_area():
    """'left' or 'right'."""
    area = _params().GetString("SidebarArea", "right")
    return area if area in ("left", "right") else "right"


def set_sidebar_area(area):
    _params().SetString("SidebarArea", area if area in ("left", "right") else "right")


# -- Full-app Rally theme ----------------------------------------------------

APP_THEME_AUTO = "auto"         # Rally Dark or Light, matching FreeCAD's palette (default)
APP_THEME_FREECAD = "freecad"   # leave FreeCAD's own theme alone
APP_THEMES = (APP_THEME_AUTO, THEME_DARK, THEME_LIGHT, APP_THEME_FREECAD)


def app_theme():
    value = _params().GetString("AppTheme", APP_THEME_AUTO)
    return value if value in APP_THEMES else APP_THEME_AUTO


def set_app_theme(value):
    _params().SetString("AppTheme", value if value in APP_THEMES else APP_THEME_AUTO)


def view_background_applied():
    return _params().GetBool("ViewBackgroundApplied", False)


def set_view_background_applied(value):
    _params().SetBool("ViewBackgroundApplied", bool(value))


# -- Auto-update -------------------------------------------------------------

def auto_update():
    return _params().GetBool("AutoUpdate", True)


def set_auto_update(value):
    _params().SetBool("AutoUpdate", bool(value))


def installed_sha():
    return _params().GetString("InstalledSha", "")


def set_installed_sha(sha):
    _params().SetString("InstalledSha", sha)
