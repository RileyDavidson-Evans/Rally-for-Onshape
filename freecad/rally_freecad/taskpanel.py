"""Confirm/cancel FreeCAD's active Task panel dialog (feature editing)."""

import FreeCADGui as Gui

from .qt import QtWidgets

_TASKVIEW_CLASS = "TaskView"


def dialog_open():
    try:
        return bool(Gui.Control.activeDialog())
    except Exception:
        return False


def _task_button_box():
    """The visible button box inside FreeCAD's Task view, if any."""
    mw = Gui.getMainWindow()
    for box in mw.findChildren(QtWidgets.QDialogButtonBox):
        if not box.isVisible():
            continue
        widget = box.parentWidget()
        while widget is not None:
            if _TASKVIEW_CLASS in widget.metaObject().className():
                return box
            widget = widget.parentWidget()
    return None


def _click_first(box, roles):
    for role in roles:
        button = box.button(role)
        if button is not None and button.isEnabled():
            button.click()
            return True
    return False


def accept():
    box = _task_button_box()
    SB = QtWidgets.QDialogButtonBox.StandardButton
    if box is not None and _click_first(box, (SB.Ok, SB.Apply, SB.Close, SB.Yes)):
        return
    try:
        dialog = Gui.Control.activeTaskDialog()
        if dialog is not None and hasattr(dialog, "accept"):
            dialog.accept()
    except Exception:
        pass


def reject():
    box = _task_button_box()
    SB = QtWidgets.QDialogButtonBox.StandardButton
    if box is not None and _click_first(box, (SB.Cancel, SB.Close, SB.No)):
        return
    try:
        Gui.Control.closeDialog()
    except Exception:
        pass
