"""Rally settings: appearance plus per-context quick-action lists."""

import FreeCADGui as Gui

from . import commands, settings
from .context import current_context
from .defaults import DEFAULT_ACTIONS
from .qt import QtCore, QtWidgets


class AppearanceGroup(QtWidgets.QGroupBox):
    def __init__(self, parent=None):
        super().__init__("Appearance", parent)
        form = QtWidgets.QFormLayout(self)

        self.theme = QtWidgets.QComboBox()
        self.theme.addItems(["Follow FreeCAD", "Dark", "Light"])
        self.theme.setCurrentIndex(settings.THEMES.index(settings.theme_mode()))
        form.addRow("Theme", self.theme)

        self.size = QtWidgets.QComboBox()
        self.size.addItems(list(settings.BUTTON_SIZES))
        self.size.setCurrentText(settings.button_size_name())
        form.addRow("Button size", self.size)

        self.vertical = QtWidgets.QCheckBox("Vertical toolbar")
        self.vertical.setChecked(settings.is_vertical())
        form.addRow("", self.vertical)

    def save(self):
        settings.set_theme_mode(settings.THEMES[self.theme.currentIndex()])
        settings.set_button_size_name(self.size.currentText())
        settings.set_vertical(self.vertical.isChecked())


def _command_item(name):
    info = commands.get_info(name)
    label = f"{info['menuText']}  ({name})" if info else name
    item = QtWidgets.QListWidgetItem(label)
    item.setData(QtCore.Qt.ItemDataRole.UserRole, name)
    action = commands.get_action(name)
    if action is not None:
        item.setIcon(action.icon())
    return item


class CommandPicker(QtWidgets.QWidget):
    """Searchable list of every registered FreeCAD command."""

    picked = QtCore.Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.search = QtWidgets.QLineEdit()
        self.search.setPlaceholderText("Search commands…")
        self.list = QtWidgets.QListWidget()
        add = QtWidgets.QPushButton("Add →")
        layout.addWidget(self.search)
        layout.addWidget(self.list)
        layout.addWidget(add)

        self._all = commands.available_commands()
        self.search.textChanged.connect(self._filter)
        self.list.itemDoubleClicked.connect(self._emit)
        add.clicked.connect(lambda: self._emit(self.list.currentItem()))
        self._filter("")

    def _filter(self, text):
        self.list.clear()
        needle = text.lower()
        for name in self._all:
            if needle and needle not in name.lower():
                continue
            self.list.addItem(_command_item(name))

    def _emit(self, item):
        if item is not None:
            self.picked.emit(item.data(QtCore.Qt.ItemDataRole.UserRole))


class ActionListEditor(QtWidgets.QWidget):
    """Ordered list of commands for the selected context."""

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.list = QtWidgets.QListWidget()
        self.list.setDragDropMode(QtWidgets.QAbstractItemView.DragDropMode.InternalMove)
        layout.addWidget(self.list)

        row = QtWidgets.QHBoxLayout()
        for label, slot in (("↑", self._up), ("↓", self._down), ("Remove", self._remove)):
            btn = QtWidgets.QPushButton(label)
            btn.clicked.connect(slot)
            row.addWidget(btn)
        layout.addLayout(row)

    def set_commands(self, names):
        self.list.clear()
        for name in names:
            self.list.addItem(_command_item(name))

    def add(self, name):
        if name not in self.commands():
            self.list.addItem(_command_item(name))

    def commands(self):
        return [
            self.list.item(i).data(QtCore.Qt.ItemDataRole.UserRole)
            for i in range(self.list.count())
        ]

    def _move(self, step):
        row = self.list.currentRow()
        target = row + step
        if row < 0 or not 0 <= target < self.list.count():
            return
        item = self.list.takeItem(row)
        self.list.insertItem(target, item)
        self.list.setCurrentRow(target)

    def _up(self):
        self._move(-1)

    def _down(self):
        self._move(1)

    def _remove(self):
        row = self.list.currentRow()
        if row >= 0:
            self.list.takeItem(row)


class QuickActionsGroup(QtWidgets.QGroupBox):
    def __init__(self, parent=None):
        super().__init__("Quick actions", parent)
        layout = QtWidgets.QVBoxLayout(self)

        top = QtWidgets.QHBoxLayout()
        top.addWidget(QtWidgets.QLabel("When in"))
        self.context = QtWidgets.QComboBox()
        contexts = list(DEFAULT_ACTIONS)
        try:
            contexts += [w for w in Gui.listWorkbenches() if w not in contexts]
        except Exception:
            pass
        self.context.addItems(contexts)
        current = current_context()
        if current in contexts:
            self.context.setCurrentText(current)
        top.addWidget(self.context, 1)
        reset = QtWidgets.QPushButton("Reset to defaults")
        top.addWidget(reset)
        layout.addLayout(top)

        lists = QtWidgets.QHBoxLayout()
        self.picker = CommandPicker()
        self.editor = ActionListEditor()
        lists.addWidget(self.picker, 1)
        lists.addWidget(self.editor, 1)
        layout.addLayout(lists)

        self._edits = {}
        self._shown = None
        self.picker.picked.connect(self.editor.add)
        self.context.currentTextChanged.connect(self._show)
        reset.clicked.connect(self._reset)
        self._show(self.context.currentText())

    def _show(self, ctx):
        if self._shown is not None:
            self._edits[self._shown] = self.editor.commands()
        self._shown = ctx
        self.editor.set_commands(self._edits.get(ctx, settings.actions_for(ctx)))

    def _reset(self):
        ctx = self.context.currentText()
        default = DEFAULT_ACTIONS.get(ctx, DEFAULT_ACTIONS["Default"])
        self.editor.set_commands(default)

    def save(self):
        self._edits[self._shown] = self.editor.commands()
        for ctx, names in self._edits.items():
            settings.set_actions_for(ctx, names)


class SettingsDialog(QtWidgets.QDialog):
    def __init__(self, parent=None):
        super().__init__(parent or Gui.getMainWindow())
        self.setWindowTitle("Rally settings")
        self.resize(760, 560)
        layout = QtWidgets.QVBoxLayout(self)
        self.appearance = AppearanceGroup()
        self.actions = QuickActionsGroup()
        layout.addWidget(self.appearance)
        layout.addWidget(self.actions, 1)

        buttons = QtWidgets.QDialogButtonBox(
            QtWidgets.QDialogButtonBox.StandardButton.Save
            | QtWidgets.QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def accept(self):
        self.appearance.save()
        self.actions.save()
        super().accept()
