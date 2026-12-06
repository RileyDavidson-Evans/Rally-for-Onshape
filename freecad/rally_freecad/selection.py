"""Classifies the current 3D selection into a radial-menu kind."""

import FreeCADGui as Gui

from .defaults import (
    SEL_MULTI_EDGE,
    SEL_MULTI_FACE,
    SEL_SINGLE_EDGE,
    SEL_SINGLE_FACE,
    SEL_VERTICES,
)


def selected_subelements():
    """Flat list of sub-element names like 'Face3', 'Edge7', 'Vertex2'."""
    names = []
    for sel in Gui.Selection.getSelectionEx():
        names.extend(sel.SubElementNames or ())
    return names


def selection_kind():
    """A SEL_* kind when every selected item is the same type, else None."""
    subs = selected_subelements()
    if not subs:
        return None
    prefixes = {"".join(ch for ch in s if ch.isalpha()) for s in subs}
    if len(prefixes) != 1:
        return None
    prefix = prefixes.pop()
    multiple = len(subs) > 1
    if prefix == "Face":
        return SEL_MULTI_FACE if multiple else SEL_SINGLE_FACE
    if prefix == "Edge":
        return SEL_MULTI_EDGE if multiple else SEL_SINGLE_EDGE
    if prefix == "Vertex":
        return SEL_VERTICES
    return None
