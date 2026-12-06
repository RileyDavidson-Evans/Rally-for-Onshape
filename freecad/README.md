# Rally for FreeCAD

A native FreeCAD version of [Rally for Onshape](../README.md), plus a modern, shadcn/Shapr3D-style theme for the whole app.

> **Status:** early preview (v0.2.0). Requires FreeCAD 1.0 or later.

## Features

| Feature | Status |
|---|---|
| Floating, draggable toolbar over the 3D view | ✅ |
| Context-aware actions (Sketch, Part Design, Part, others) | ✅ |
| Dark/light theme (follows FreeCAD or forced) | ✅ |
| Compact / Comfortable / Touch button sizes | ✅ |
| Horizontal or vertical layout | ✅ |
| Per-context quick-action editor | ✅ |
| Floating numeric keypad for value/dimension fields | ✅ |
| Radial menu for face / edge / vertex selections | ✅ |
| Pen sidebar (dockable; undo/redo, confirm/cancel, tools) | ✅ |
| Rally Dark / Rally Light full-app theme | ✅ |

## Install (manual)

1. Find your FreeCAD user Mod folder: in FreeCAD's Python console run
   `App.getUserAppDataDir() + "Mod"`.
2. Copy this `freecad/` folder into it and rename it to `Rally`
   (or symlink it there while developing).
3. Restart FreeCAD. The toolbar appears at the bottom of the 3D view.

Show or hide it with **Tools → Rally toolbar**. **Tools → Rally pen sidebar** does the same for the sidebar. Everything else is under **Tools → Rally settings…** or the ⚙ button.

## Auto-update

On every startup Rally checks the `freecad-addon` branch in the background. If there's a newer commit, it downloads it, verifies it, and replaces the installed files. The new version runs after your next restart, and a status-bar message tells you when that's needed. You can turn this off in Rally settings → **Update Rally automatically on startup**.

Auto-update is skipped when the add-on folder is a git checkout or a symlink, so local development is never overwritten. That includes Addon Manager installs, which the Addon Manager updates itself.

## Modern theme

The Rally theme is **on by default**. It picks Rally Dark or Rally Light to match FreeCAD's current theme, and on first run it sets a matching gradient for the 3D view background. To force one of them, choose **App theme → Rally Dark** or **Rally Light** in Rally settings. Choose **FreeCAD default** to turn the theme off. It restyles menus, toolbars, inputs, tabs, panels, trees, the Task panel and scrollbars with a flat zinc palette, rounded corners and a blue accent. Choose **FreeCAD default** to switch back.

The same themes ship as FreeCAD **preference packs** (`PreferencePacks/`), which also set a matching gradient for the 3D view background. Load them from **Edit → Preferences → General → Preference packs**. After editing `rally_freecad/app_theme.py`, regenerate the packs with `python3 tools/build_qss.py`.

## Feature notes

| Feature | Behaviour |
|---|---|
| Keypad | Appears below the focused number field. Uses real key presses, so units and expressions validate normally. Setting: touchscreens only (default), always, or off |
| Radial menu | Appears at the cursor when you pick faces, edges or vertices in the 3D view. Turned off while editing a sketch |
| Pen sidebar | A dock you can move left, right or floating. On by default only on touchscreen devices |
| Quick actions | Rally settings lets you edit each list: toolbar contexts (Sketch, each workbench) and radial-menu selection kinds |

## How it works

- Each button reuses FreeCAD's own `QAction` for its command, so icons, tooltips, shortcuts and enabled/checked state match the native toolbars.
- The context is "Sketch" while a sketch is open for editing. Otherwise it's the active workbench.
- Settings are stored under `User parameter:BaseApp/Preferences/Mod/Rally`.

## Layout

| File | Purpose |
|---|---|
| `InitGui.py` | Startup entry point |
| `rally_freecad/app.py` | Lifecycle, menu commands |
| `rally_freecad/toolbar.py` | Floating toolbar |
| `rally_freecad/widgets.py` | Button, drag handle, separator |
| `rally_freecad/context.py` | Sketch/workbench detection |
| `rally_freecad/theme.py` | Dark/light tokens and stylesheet |
| `rally_freecad/settings.py` | Persistent settings |
| `rally_freecad/settings_dialog.py` | Settings UI |
| `rally_freecad/defaults.py` | Default quick actions |
| `rally_freecad/numpad.py`, `numpad_keys.py` | Floating keypad |
| `rally_freecad/radial.py`, `selection.py` | Radial selection menu |
| `rally_freecad/sidebar.py`, `taskpanel.py` | Pen sidebar, Task panel confirm/cancel |
| `rally_freecad/app_theme.py`, `apply_app_theme.py` | Full-app theme |
| `PreferencePacks/`, `tools/build_qss.py` | Theme preference packs |

## Addon Manager

FreeCAD's Addon Manager expects `package.xml` at the root of a repository. To list Rally there, move this folder into its own repository, e.g. `rally-for-freecad`.
