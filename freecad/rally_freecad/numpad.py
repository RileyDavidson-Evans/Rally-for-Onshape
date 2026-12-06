"""Floating numeric keypad for dimension and value entry.

Appears next to the focused numeric field (FreeCAD quantity/spin boxes,
expression fields, sketch on-view parameters) and types into it with real key
events, so FreeCAD's validators and unit parsing run as if typed.
"""

from . import settings
from .numpad_keys import COMMAND_ROW, PAGES
from .qt import QtCore, QtGui, QtWidgets
from .theme import ThemedPanel
from .touch import has_touchscreen
from .widgets import DragHandle

_KEY_SIZE = {"Compact": 36, "Comfortable": 44, "Touch": 52}
_GAP = 8
_NUMERIC_LINE_EDITS = {
    "Gui::InputField",
    "Gui::ExpressionLineEdit",
    "Gui::ExpressionTextEdit",
}


# -- target detection -----------------------------------------------------------

def _class_name(widget):
    return widget.metaObject().className()


def numeric_target(widget):
    """The editable widget the numpad should type into, or None."""
    if widget is None:
        return None
    if isinstance(widget, QtWidgets.QLineEdit):
        parent = widget.parentWidget()
        if isinstance(parent, QtWidgets.QAbstractSpinBox):
            widget = parent
    if isinstance(widget, QtWidgets.QAbstractSpinBox):
        return None if widget.isReadOnly() else widget
    if isinstance(widget, QtWidgets.QLineEdit) and not widget.isReadOnly():
        if _class_name(widget) in _NUMERIC_LINE_EDITS:
            return widget
        validator = widget.validator()
        if isinstance(validator, (QtGui.QDoubleValidator, QtGui.QIntValidator)):
            return widget
    return None


def numpad_wanted():
    mode = settings.numpad_mode()
    if mode == settings.NUMPAD_OFF:
        return False
    if mode == settings.NUMPAD_ALWAYS:
        return True
    return has_touchscreen()


# -- key sending ------------------------------------------------------------------

def _send_key(target, qt_key, text=""):
    for kind in (QtCore.QEvent.Type.KeyPress, QtCore.QEvent.Type.KeyRelease):
        event = QtGui.QKeyEvent(kind, qt_key, QtCore.Qt.KeyboardModifier.NoModifier, text)
        QtWidgets.QApplication.sendEvent(target, event)


def type_text(target, text):
    _send_key(target, 0, text)


def backspace(target):
    _send_key(target, QtCore.Qt.Key.Key_Backspace)


def clear(target):
    target.selectAll()
    backspace(target)


def press(target, key_name):
    _send_key(target, getattr(QtCore.Qt.Key, key_name))


# -- widgets ----------------------------------------------------------------------

class NumpadKey(QtWidgets.QPushButton):
    """One key. Never takes focus, so the target field keeps it."""

    def __init__(self, key, size, parent=None):
        super().__init__(key.label, parent)
        self.key = key
        self.setFocusPolicy(QtCore.Qt.FocusPolicy.NoFocus)
        self.setMinimumSize(size, size)
        self.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Fixed)
        self.setProperty("rallyRole", key.role)
        font = self.font()
        font.setPixelSize(int(size * 0.38))
        self.setFont(font)
        if key.kind == "backspace":
            self.setAutoRepeat(True)


class NumpadPage(QtWidgets.QWidget):
    """A grid of keys for one tab (numbers, units or functions)."""

    key_pressed = QtCore.Signal(object)

    def __init__(self, rows, size, parent=None):
        super().__init__(parent)
        grid = QtWidgets.QGridLayout(self)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setSpacing(4)
        for r, row in enumerate(rows):
            for c, key in enumerate(row):
                button = NumpadKey(key, size)
                button.clicked.connect(lambda _=False, k=key: self.key_pressed.emit(k))
                grid.addWidget(button, r, c)


class PageTabs(QtWidgets.QWidget):
    """Segmented control choosing the visible page."""

    page_selected = QtCore.Signal(int)

    def __init__(self, labels, size, parent=None):
        super().__init__(parent)
        row = QtWidgets.QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(4)
        self._group = QtWidgets.QButtonGroup(self)
        for i, label in enumerate(labels):
            button = QtWidgets.QPushButton(label)
            button.setCheckable(True)
            button.setFocusPolicy(QtCore.Qt.FocusPolicy.NoFocus)
            button.setMinimumHeight(int(size * 0.7))
            self._group.addButton(button, i)
            row.addWidget(button)
        self._group.button(0).setChecked(True)
        if hasattr(self._group, "idClicked"):  # Qt 5.15+ / Qt6
            self._group.idClicked.connect(self.page_selected.emit)
        else:
            self._group.buttonClicked[int].connect(self.page_selected.emit)


class NumpadHeader(QtWidgets.QWidget):
    closed = QtCore.Signal()

    def __init__(self, size, parent=None):
        super().__init__(parent)
        row = QtWidgets.QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        self.handle = DragHandle(False, int(size * 0.7))
        title = QtWidgets.QLabel("Rally keypad")
        close = QtWidgets.QToolButton()
        close.setText("✕")
        close.setFocusPolicy(QtCore.Qt.FocusPolicy.NoFocus)
        close.setFixedSize(int(size * 0.7), int(size * 0.7))
        close.clicked.connect(self.closed.emit)
        row.addWidget(self.handle)
        row.addWidget(title, 1)
        row.addWidget(close)


class FloatingNumpad(ThemedPanel, QtWidgets.QFrame):
    key_pressed = QtCore.Signal(object)
    dismissed = QtCore.Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("RallyNumpad")
        self.setAttribute(QtCore.Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setFocusPolicy(QtCore.Qt.FocusPolicy.NoFocus)
        self.user_moved = False
        self._build()

    def _build(self):
        size = _KEY_SIZE.get(settings.button_size_name(), 44)
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(8, 6, 8, 8)
        layout.setSpacing(6)

        header = NumpadHeader(size)
        header.closed.connect(self.dismissed.emit)
        header.handle.dragged.connect(self._move_by)
        layout.addWidget(header)

        tabs = PageTabs([label for label, _ in PAGES], size)
        layout.addWidget(tabs)

        self.pages = QtWidgets.QStackedWidget()
        for _, rows in PAGES:
            page = NumpadPage(rows, size)
            page.key_pressed.connect(self.key_pressed.emit)
            self.pages.addWidget(page)
        tabs.page_selected.connect(self.pages.setCurrentIndex)
        layout.addWidget(self.pages)

        commands = QtWidgets.QHBoxLayout()
        commands.setSpacing(4)
        for key in COMMAND_ROW:
            button = NumpadKey(key, int(size * 0.8))
            button.clicked.connect(lambda _=False, k=key: self.key_pressed.emit(k))
            commands.addWidget(button)
        layout.addLayout(commands)
        self.setFixedWidth(size * 4 + 4 * 3 + 16)

    def _move_by(self, delta):
        self.user_moved = True
        self.move(self._clamped(self.pos() + delta))

    def _clamped(self, point):
        area = self.parentWidget().rect()
        x = max(0, min(point.x(), area.width() - self.width()))
        y = max(0, min(point.y(), area.height() - self.height()))
        return QtCore.QPoint(x, y)

    def place_near(self, target):
        """Below the target field, or above it if there's no room."""
        if self.user_moved:
            return
        host = self.parentWidget()
        self.adjustSize()
        top_left = target.mapTo(host, QtCore.QPoint(0, 0))
        below = top_left.y() + target.height() + _GAP
        y = below if below + self.height() <= host.height() else top_left.y() - self.height() - _GAP
        self.move(self._clamped(QtCore.QPoint(top_left.x(), y)))


class NumpadController(QtCore.QObject):
    """Watches focus and shows the numpad for numeric fields."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._pad = None
        self._target = None
        self._dismissed_target = None
        self._app = QtWidgets.QApplication.instance()
        self._app.focusChanged.connect(self._on_focus_changed)

    def shutdown(self):
        try:
            self._app.focusChanged.disconnect(self._on_focus_changed)
        except Exception:
            pass
        self._hide()

    def refresh_theme(self):
        if self._pad is not None:
            self._pad.deleteLater()
            self._pad = None
        if self._target is not None:
            self._show(self._target)

    # -- focus handling ---------------------------------------------------------

    def _on_focus_changed(self, _old, new):
        target = numeric_target(new)
        if target is None or not numpad_wanted():
            if new is not None:  # focus moved somewhere non-numeric
                self._hide()
            return
        if target is self._dismissed_target:
            return
        self._dismissed_target = None
        self._show(target)

    def _show(self, target):
        self._target = target
        host = target.window()
        if self._pad is None or self._pad.parentWidget() is not host:
            if self._pad is not None:
                self._pad.deleteLater()
            self._pad = FloatingNumpad(host)
            self._pad.apply_theme()
            self._pad.key_pressed.connect(self._on_key)
            self._pad.dismissed.connect(self._dismiss)
        if target is not getattr(self, "_watched", None):
            target.destroyed.connect(self._hide)
            self._watched = target
        self._pad.place_near(target)
        self._pad.show()
        self._pad.raise_()

    def _hide(self, *_):
        self._target = None
        if self._pad is not None:
            self._pad.hide()
            self._pad.user_moved = False

    def _dismiss(self):
        self._dismissed_target = self._target
        self._hide()

    # -- typing -------------------------------------------------------------------

    def _on_key(self, key):
        target = self._target
        if target is None:
            return
        if key.kind == "text":
            type_text(target, key.value)
        elif key.kind == "backspace":
            backspace(target)
        elif key.kind == "clear":
            clear(target)
        elif key.kind == "key":
            press(target, key.value)
            if key.value in ("Key_Return", "Key_Escape"):
                self._hide()
