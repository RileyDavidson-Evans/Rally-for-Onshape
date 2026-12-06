"""Radial quick-action menu that pops up next to a face/edge/vertex selection.

Port of Rally's SmartFloatingActions + RadialContextMenu: buttons fan out in an
arc above the point where you picked, with a close button in the middle.
"""

import math

import FreeCADGui as Gui

from . import settings
from .context import current_context
from .defaults import SKETCH
from .qt import QtCore, QtGui, QtWidgets
from .selection import selected_subelements, selection_kind
from .theme import ThemedPanel, panel_stylesheet, tokens
from .widgets import ActionButton

_RADIUS_FACTOR = 1.55   # arc radius relative to button size
_ANGLE_STEP = 44        # degrees between buttons (same as Rally)
_DEBOUNCE_MS = 80
_VIEW_CLASS_HINTS = ("View3D", "Quarter", "SoQt", "QOpenGLWidget", "QGLWidget")


def arc_offsets(count, radius):
    """(x, y) offsets for ``count`` buttons on an arc centred straight up."""
    if count <= 1:
        return [(0.0, -radius)]
    total = (count - 1) * _ANGLE_STEP
    start = -90 - total / 2
    out = []
    for i in range(count):
        rad = math.radians(start + i * _ANGLE_STEP)
        out.append((math.cos(rad) * radius, math.sin(rad) * radius))
    return out


def cursor_over_3d_view():
    widget = QtWidgets.QApplication.widgetAt(QtGui.QCursor.pos())
    while widget is not None:
        name = widget.metaObject().className()
        if any(hint in name for hint in _VIEW_CLASS_HINTS):
            return True
        widget = widget.parentWidget()
    return False


class RadialMenu(ThemedPanel, QtWidgets.QWidget):
    """The arc of buttons. Masked so empty space doesn't block the 3D view."""

    closed = QtCore.Signal()

    def __init__(self, host):
        super().__init__(host)
        self.setObjectName("RallyRadial")
        self.setAttribute(QtCore.Qt.WidgetAttribute.WA_StyledBackground, True)
        self._buttons = []

    def apply_theme(self):
        super().apply_theme()
        t = tokens(self._rally_mode)
        size = settings.button_size()
        self.setStyleSheet(
            panel_stylesheet(self.objectName(), self._rally_mode)
            + f"""
            #RallyRadial {{ background: transparent; border: none; }}
            #RallyRadial QToolButton {{
                background: {t['surface_solid']};
                border: 1px solid {t['border']};
                border-radius: {size // 2}px;
            }}
            #RallyRadial QToolButton#RallyRadialClose {{ color: {t['muted']}; }}
            """
        )

    def populate(self, commands, center):
        for button in self._buttons:
            button.deleteLater()
        self._buttons = []

        size = settings.button_size()
        radius = size * _RADIUS_FACTOR
        offsets = arc_offsets(len(commands), radius)
        pad = size // 2 + 2
        extent = int(radius + pad)
        self.resize(extent * 2, int(radius + pad * 2))
        origin = QtCore.QPointF(extent, radius + pad)  # menu centre, local coords

        region = QtGui.QRegion()
        for name, (dx, dy) in zip(commands, offsets):
            button = ActionButton(name, size, self)
            button.clicked.connect(self.closed.emit)
            self._place(button, origin + QtCore.QPointF(dx, dy), size)
            region = region.united(self._circle(button))
            self._buttons.append(button)

        close = QtWidgets.QToolButton(self)
        close.setObjectName("RallyRadialClose")
        close.setText("✕")
        close.setToolTip("Close")
        close.setFixedSize(int(size * 0.8), int(size * 0.8))
        close.setFocusPolicy(QtCore.Qt.FocusPolicy.NoFocus)
        close.clicked.connect(self.closed.emit)
        self._place(close, origin, int(size * 0.8))
        region = region.united(self._circle(close))
        self._buttons.append(close)

        self.setMask(region)
        self._move_center_to(center, origin)

    @staticmethod
    def _place(widget, centre, size):
        widget.move(int(centre.x() - size / 2), int(centre.y() - size / 2))
        widget.show()

    @staticmethod
    def _circle(widget):
        return QtGui.QRegion(widget.geometry(), QtGui.QRegion.RegionType.Ellipse)

    def _move_center_to(self, center, origin):
        host = self.parentWidget().rect()
        x = int(center.x() - origin.x())
        y = int(center.y() - origin.y())
        x = max(0, min(x, host.width() - self.width()))
        y = max(0, min(y, host.height() - self.height()))
        self.move(x, y)


class _SelectionObserver:
    """FreeCAD selection observer that forwards every change to a callback."""

    def __init__(self, callback):
        self._callback = callback

    def addSelection(self, *_):
        self._callback()

    def removeSelection(self, *_):
        self._callback()

    def setSelection(self, *_):
        self._callback()

    def clearSelection(self, *_):
        self._callback()


class RadialController(QtCore.QObject):
    def __init__(self, host):
        super().__init__(host)
        self._host = host
        self._menu = None
        self._signature = None
        self._timer = QtCore.QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.setInterval(_DEBOUNCE_MS)
        self._timer.timeout.connect(self._update)
        self._observer = _SelectionObserver(self._timer.start)
        Gui.Selection.addObserver(self._observer)

    def shutdown(self):
        try:
            Gui.Selection.removeObserver(self._observer)
        except Exception:
            pass
        self._hide()

    def refresh_theme(self):
        if self._menu is not None:
            self._menu.apply_theme()

    def _update(self):
        if not settings.radial_enabled() or current_context() == SKETCH:
            self._hide()
            return
        kind = selection_kind()
        signature = (kind, tuple(selected_subelements()))
        if kind is None:
            self._hide()
            return
        if signature == self._signature:
            return
        self._signature = signature
        if not cursor_over_3d_view():
            self._hide(keep_signature=True)
            return
        commands = [c for c in settings.actions_for(kind) if Gui.Command.get(c) is not None]
        if not commands:
            self._hide(keep_signature=True)
            return
        self._show(commands)

    def _show(self, commands):
        if self._menu is None:
            self._menu = RadialMenu(self._host)
            self._menu.apply_theme()
            self._menu.closed.connect(lambda: self._hide(keep_signature=True))
        center = self._host.mapFromGlobal(QtGui.QCursor.pos())
        self._menu.populate(commands, center)
        self._menu.show()
        self._menu.raise_()

    def _hide(self, keep_signature=False):
        if not keep_signature:
            self._signature = None
        if self._menu is not None:
            self._menu.hide()
