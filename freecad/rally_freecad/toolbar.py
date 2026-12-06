"""Floating, draggable quick-action toolbar overlaid on FreeCAD's 3D area."""

import FreeCADGui as Gui

from . import settings, theme
from .context import ContextWatcher
from .defaults import FIXED_ACTIONS
from .qt import QtCore, QtWidgets
from .widgets import ActionButton, DragHandle, IconButton, Separator

_MARGIN = 12


class FloatingToolbar(QtWidgets.QFrame):
    settings_requested = QtCore.Signal()

    def __init__(self, host):
        super().__init__(host)
        self.setObjectName("RallyToolbar")
        self.setAttribute(QtCore.Qt.WidgetAttribute.WA_StyledBackground, True)
        self._host = host
        self._mode = None
        self._layout = None

        self.watcher = ContextWatcher(self)
        self.watcher.changed.connect(lambda _ctx: self.rebuild())
        host.installEventFilter(self)

    # -- lifecycle -----------------------------------------------------------

    def start(self):
        self.apply_theme()
        self.watcher.start()
        self.rebuild()
        self.show()
        self.raise_()

    def shutdown(self):
        self.watcher.stop()
        self._host.removeEventFilter(self)
        self.hide()
        self.deleteLater()

    # -- building ------------------------------------------------------------

    def rebuild(self):
        """Recreate buttons for the current context, size and orientation."""
        if self._layout is not None:
            while self._layout.count():
                item = self._layout.takeAt(0)
                if item.widget():
                    item.widget().deleteLater()
            QtWidgets.QWidget().setLayout(self._layout)  # detach old layout

        vertical = settings.is_vertical()
        size = settings.button_size()
        layout = QtWidgets.QVBoxLayout() if vertical else QtWidgets.QHBoxLayout()
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(4)

        handle = DragHandle(vertical, size)
        handle.dragged.connect(self._move_by)
        handle.released.connect(self._save_position)
        layout.addWidget(handle)

        context = self.watcher.context or ""
        for name in settings.actions_for(context):
            layout.addWidget(ActionButton(name, size))

        layout.addWidget(Separator(vertical, size))
        for name in FIXED_ACTIONS:
            layout.addWidget(ActionButton(name, size))

        gear = IconButton("⚙", "Rally settings", size)
        gear.clicked.connect(self.settings_requested.emit)
        layout.addWidget(gear)

        self.setLayout(layout)
        self._layout = layout
        self.adjustSize()
        self._place()

    # -- theming -------------------------------------------------------------

    def apply_theme(self):
        self._mode = theme.resolved_mode()
        self.setStyleSheet(theme.toolbar_stylesheet(self._mode))

    def changeEvent(self, event):
        # Follow FreeCAD when the user switches its theme (auto mode only).
        if event.type() == QtCore.QEvent.Type.PaletteChange:
            if theme.resolved_mode() != self._mode:
                self.apply_theme()
        super().changeEvent(event)

    # -- positioning ---------------------------------------------------------

    def eventFilter(self, obj, event):
        if obj is self._host and event.type() == QtCore.QEvent.Type.Resize:
            self._place()
        return False

    def _place(self):
        saved = settings.position()
        if saved is None:
            host = self._host.rect()
            x = (host.width() - self.width()) // 2
            y = host.height() - self.height() - _MARGIN * 3
            self.move(*self._clamp(x, y))
        else:
            self.move(*self._clamp(*saved))
        self.raise_()

    def _clamp(self, x, y):
        host = self._host.rect()
        x = max(_MARGIN, min(x, host.width() - self.width() - _MARGIN))
        y = max(_MARGIN, min(y, host.height() - self.height() - _MARGIN))
        return x, y

    def _move_by(self, delta):
        target = self.pos() + delta
        self.move(*self._clamp(target.x(), target.y()))

    def _save_position(self):
        settings.set_position(self.x(), self.y())


def find_host():
    """The 3D/MDI area the toolbar floats over."""
    mw = Gui.getMainWindow()
    return mw.findChild(QtWidgets.QMdiArea) or mw.centralWidget()
