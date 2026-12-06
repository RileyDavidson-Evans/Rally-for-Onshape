# Rally for FreeCAD — runs once when FreeCAD's GUI starts.
#
# FreeCAD executes this file with the add-on folder on sys.path, so the
# package is importable directly. Rally is not a workbench: the toolbar floats
# over the 3D view in every workbench.

import FreeCAD as App

try:
    import rally_freecad.app as _rally_app

    _rally_app.register()
except Exception as exc:  # never break FreeCAD startup
    App.Console.PrintError(f"Rally for FreeCAD failed to load: {exc}\n")
