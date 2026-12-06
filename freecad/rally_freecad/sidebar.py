"""Pen sidebar: a dockable, touch-sized panel of tools.

Port of Rally's PenSidebar. It's a native QDockWidget, so it docks
left or right or floats. Top section: settings, fullscreen, undo/redo,
cancel/confirm for the active feature. Below that are the tools for the
current context (Sketch or workbench).
"""

import FreeCADGui as Gui

from . import settings, taskpanel
from .context import ContextWatcher
from .defaults import FIXED_ACTIONS
from .qt import QtCore, QtWidgets
from .theme import ThemedPanel
from .widgets import ActionButton, IconButton, Separator

_COLUMNS = 2
_STATE_POLL_MS = 300


class UtilityGrid(QtWidgets.QWidget):
    """Settings, fullscreen, undo/redo, cancel/confirm."""

    settings_requested = QtCore.Signal()

    def __init__(self, size, parent=None):
        super().__init__(parent)
        grid = QtWidgets.QGridLayout(self)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setSpacing(4)

        gear = IconButton("⚙", "Rally settings", size)
        gear.clicked.connect(self.settings_requested.emit)
        grid.addWidget(gear, 0, 0)
        grid.addWidget(ActionButton("Std_MainFullscreen", size), 0, 1)

        for i, name in enumerate(FIXED_ACTIONS):
            grid.addWidget(ActionButton(name, size), 1, i)

        self.cancel = IconButton("✕", "Cancel feature", size)
        self.confirm = IconButton("✓", "Confirm feature", size)
        self.cancel.clicked.connect(taskpanel.reject)
        self.confirm.clicked.connect(taskpanel.accept)
        grid.addWidget(self.cancel, 2, 0)
        grid.addWidget(self.confirm, 2, 1)
        self.refresh()

    def refresh(self):
        open_ = taskpanel.dialog_open()
        self.cancel.setEnabled(open_)
        self.confirm.setEnabled(open_)


class ToolGrid(QtWidgets.QWidget):
    """The tools configured for one context, two per row."""

    def __init__(self, commands, size, parent=None):
        super().__init__(parent)
        grid = QtWidgets.QGridLayout(self)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setSpacing(4)
        for i, name in enumerate(commands):
            grid.addWidget(ActionButton(name, size), i // _COLUMNS, i % _COLUMNS)
        grid.setRowStretch(grid.rowCount(), 1)


class SidebarPanel(ThemedPanel, QtWidgets.QFrame):
    settings_requested = QtCore.Signal()

    SOLID = True

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("RallySidebar")
        self.setAttribute(QtCore.Qt.WidgetAttribute.WA_StyledBackground, True)
        self._layout = QtWidgets.QVBoxLayout(self)
        self._layout.setContentsMargins(8, 8, 8, 8)
        self._layout.setSpacing(8)
        self._utility = None
        self._scroll = None

        self.watcher = ContextWatcher(self)
        self.watcher.changed.connect(lambda _ctx: self.rebuild())

        self._state_timer = QtCore.QTimer(self)
        self._state_timer.setInterval(_STATE_POLL_MS)
        self._state_timer.timeout.connect(self._refresh_state)

    def start(self):
        self.apply_theme()
        self.watcher.start()
        self.rebuild()
        self._state_timer.start()

    def stop(self):
        self.watcher.stop()
        self._state_timer.stop()

    def rebuild(self):
        while self._layout.count():
            item = self._layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        size = settings.button_size()
        self._utility = UtilityGrid(size)
        self._utility.settings_requested.connect(self.settings_requested.emit)
        self._layout.addWidget(self._utility)
        self._layout.addWidget(Separator(True, size * _COLUMNS), 0, QtCore.Qt.AlignmentFlag.AlignHCenter)

        self._scroll = QtWidgets.QScrollArea()
        self._scroll.setWidgetResizable(True)
        self._scroll.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._scroll.setWidget(ToolGrid(settings.actions_for(self.watcher.context or ""), size))
        self._layout.addWidget(self._scroll, 1)
        self.setFixedWidth(size * _COLUMNS + 4 * (_COLUMNS - 1) + 16 + 4)

    def _refresh_state(self):
        if self._utility is not None:
            self._utility.refresh()


class PenSidebar(QtWidgets.QDockWidget):
    closed_by_user = QtCore.Signal()

    def __init__(self, parent=None):
        super().__init__("Rally", parent or Gui.getMainWindow())
        self.setObjectName("RallyPenSidebarDock")
        self.setFeatures(
            QtWidgets.QDockWidget.DockWidgetFeature.DockWidgetMovable
            | QtWidgets.QDockWidget.DockWidgetFeature.DockWidgetFloatable
            | QtWidgets.QDockWidget.DockWidgetFeature.DockWidgetClosable
        )
        self.panel = SidebarPanel(self)
        self.setWidget(self.panel)
        self.dockLocationChanged.connect(self._save_area)

    def start(self):
        mw = self.parentWidget()
        area = (
            QtCore.Qt.DockWidgetArea.LeftDockWidgetArea
            if settings.sidebar_area() == "left"
            else QtCore.Qt.DockWidgetArea.RightDockWidgetArea
        )
        mw.addDockWidget(area, self)
        self.panel.start()
        self.show()

    def shutdown(self):
        self.panel.stop()
        self.parentWidget().removeDockWidget(self)
        self.deleteLater()

    def closeEvent(self, event):
        # Closing the dock with its ✕ turns the sidebar off until re-enabled.
        settings.set_sidebar_enabled(False)
        self.closed_by_user.emit()
        super().closeEvent(event)

    def _save_area(self, area):
        if area == QtCore.Qt.DockWidgetArea.LeftDockWidgetArea:
            settings.set_sidebar_area("left")
        elif area == QtCore.Qt.DockWidgetArea.RightDockWidgetArea:
            settings.set_sidebar_area("right")
