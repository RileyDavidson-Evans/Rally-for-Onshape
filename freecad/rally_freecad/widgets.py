"""Small building blocks for the floating toolbar. One job per class."""

from . import commands
from .qt import QtCore, QtGui, QtWidgets


class ActionButton(QtWidgets.QToolButton):
    """A single quick-action button bound to a FreeCAD command."""

    def __init__(self, command_name, size, parent=None):
        super().__init__(parent)
        self.command_name = command_name
        self.setToolButtonStyle(QtCore.Qt.ToolButtonStyle.ToolButtonIconOnly)
        self.setFixedSize(size, size)
        self.setIconSize(QtCore.QSize(int(size * 0.6), int(size * 0.6)))
        self.setFocusPolicy(QtCore.Qt.FocusPolicy.NoFocus)

        action = commands.get_action(command_name)
        if action is not None:
            # Shares FreeCAD's action: icon, tooltip, enabled/checked state.
            self.setDefaultAction(action)
        else:
            self.setText(command_name)
            self.setToolTip(command_name)
            self.clicked.connect(lambda: commands.run(command_name))


class IconButton(QtWidgets.QToolButton):
    """A Rally-owned button (e.g. settings) with a themed glyph."""

    def __init__(self, glyph, tooltip, size, parent=None):
        super().__init__(parent)
        self.setText(glyph)
        self.setToolTip(tooltip)
        self.setFixedSize(size, size)
        self.setFocusPolicy(QtCore.Qt.FocusPolicy.NoFocus)
        font = self.font()
        font.setPixelSize(int(size * 0.45))
        self.setFont(font)


class Separator(QtWidgets.QFrame):
    def __init__(self, vertical_toolbar, size, parent=None):
        super().__init__(parent)
        self.setObjectName("RallySeparator")
        if vertical_toolbar:
            self.setFixedSize(int(size * 0.6), 1)
        else:
            self.setFixedSize(1, int(size * 0.6))


class DragHandle(QtWidgets.QLabel):
    """Grip that moves the toolbar. Emits the drag delta and when it ends."""

    dragged = QtCore.Signal(QtCore.QPoint)
    released = QtCore.Signal()

    def __init__(self, vertical_toolbar, size, parent=None):
        super().__init__("⋯" if vertical_toolbar else "⋮", parent)
        self.setObjectName("RallyDragHandle")
        self.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        if vertical_toolbar:
            self.setFixedSize(size, int(size * 0.5))
        else:
            self.setFixedSize(int(size * 0.5), size)
        font = self.font()
        font.setPixelSize(int(size * 0.5))
        self.setFont(font)
        self.setCursor(QtGui.QCursor(QtCore.Qt.CursorShape.SizeAllCursor))
        self.setToolTip("Drag to move")
        self._last = None

    def mousePressEvent(self, event):
        self._last = event.globalPosition().toPoint() if hasattr(event, "globalPosition") else event.globalPos()
        event.accept()

    def mouseMoveEvent(self, event):
        if self._last is None:
            return
        pos = event.globalPosition().toPoint() if hasattr(event, "globalPosition") else event.globalPos()
        self.dragged.emit(pos - self._last)
        self._last = pos
        event.accept()

    def mouseReleaseEvent(self, event):
        self._last = None
        self.released.emit()
        event.accept()
