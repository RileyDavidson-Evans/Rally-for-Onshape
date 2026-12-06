"""Works out which set of quick actions should be showing.

Emits ``changed(context)`` when the user switches workbench or enters/leaves
sketch editing. Edit mode has no reliable signal across FreeCAD versions, so a
light poll covers it.
"""

import FreeCADGui as Gui

from .defaults import FALLBACK, SKETCH
from .qt import QtCore

_POLL_MS = 400


def current_context():
    doc = Gui.ActiveDocument
    if doc is not None:
        try:
            in_edit = doc.getInEdit()
        except Exception:
            in_edit = None
        obj = getattr(in_edit, "Object", None)
        if obj is not None and obj.isDerivedFrom("Sketcher::SketchObject"):
            return SKETCH
    try:
        return Gui.activeWorkbench().name()
    except Exception:
        return FALLBACK


class ContextWatcher(QtCore.QObject):
    changed = QtCore.Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._context = None
        self._timer = QtCore.QTimer(self)
        self._timer.setInterval(_POLL_MS)
        self._timer.timeout.connect(self.check)

        mw = Gui.getMainWindow()
        signal = getattr(mw, "workbenchActivated", None)
        if signal is not None:
            signal.connect(lambda *_: self.check())

    @property
    def context(self):
        return self._context

    def start(self):
        self.check()
        self._timer.start()

    def stop(self):
        self._timer.stop()

    def check(self):
        ctx = current_context()
        if ctx != self._context:
            self._context = ctx
            self.changed.emit(ctx)
