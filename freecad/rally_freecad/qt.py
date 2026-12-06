"""Qt import shim.

FreeCAD 1.x ships Qt6 (PySide6) on most builds; older builds use PySide2.
FreeCAD also provides its own ``PySide`` wrapper. Try them in that order.
"""

try:
    from PySide6 import QtCore, QtGui, QtWidgets  # noqa: F401
except ImportError:  # pragma: no cover - depends on FreeCAD build
    try:
        from PySide2 import QtCore, QtGui, QtWidgets  # noqa: F401
    except ImportError:
        from PySide import QtCore, QtGui  # noqa: F401
        from PySide import QtGui as QtWidgets  # noqa: F401
