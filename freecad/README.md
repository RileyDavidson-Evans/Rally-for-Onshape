# Rally for FreeCAD

A native FreeCAD version of [Rally for Onshape](../README.md): a floating, touch- and pen-friendly toolbar that changes its quick actions with what you're doing, styled to match FreeCAD's light or dark theme.

> **Status:** early preview (v0.1.0). Requires FreeCAD 1.0 or later.

## Features

| Feature | Status |
|---|---|
| Floating, draggable toolbar over the 3D view | ✅ |
| Context-aware actions (Sketch, Part Design, Part, others) | ✅ |
| Dark/light theme (follows FreeCAD or forced) | ✅ |
| Compact / Comfortable / Touch button sizes | ✅ |
| Horizontal or vertical layout | ✅ |
| Per-context quick-action editor | ✅ |
| Floating numeric keypad | 📋 Planned |
| Radial context menu | 📋 Planned |
| Pen sidebar | 📋 Planned |

## Install (manual)

1. Find your FreeCAD user Mod folder: in FreeCAD's Python console run
   `App.getUserAppDataDir() + "Mod"`.
2. Copy this `freecad/` folder into it and rename it to `Rally`
   (or symlink it there while developing).
3. Restart FreeCAD. The toolbar appears at the bottom of the 3D view.

Show or hide it with **Tools → Rally toolbar**. Change its settings with **Tools → Rally settings…** or the ⚙ button.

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

## Addon Manager

FreeCAD's Addon Manager expects `package.xml` at the root of a repository. To list Rally there, move this folder into its own repository, e.g. `rally-for-freecad`.
