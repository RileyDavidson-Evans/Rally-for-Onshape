"""Default quick actions per context.

A "context" is either ``Sketch`` (a sketch is open for editing) or the
internal name of the active workbench (e.g. ``PartDesignWorkbench``).
Values are FreeCAD command names; unknown or unloaded commands are skipped.
"""

SKETCH = "Sketch"
FALLBACK = "Default"

DEFAULT_ACTIONS = {
    SKETCH: [
        "Sketcher_CreatePolyline",
        "Sketcher_CreateLine",
        "Sketcher_CreateRectangle",
        "Sketcher_CreateCircle",
        "Sketcher_CreateArc",
        "Sketcher_Trimming",
        "Sketcher_Dimension",
        "Sketcher_ConstrainCoincidentUnified",
        "Sketcher_ToggleConstruction",
        "Sketcher_LeaveSketch",
    ],
    "PartDesignWorkbench": [
        "PartDesign_NewSketch",
        "PartDesign_Pad",
        "PartDesign_Pocket",
        "PartDesign_Revolution",
        "PartDesign_Hole",
        "PartDesign_Fillet",
        "PartDesign_Chamfer",
        "PartDesign_Mirrored",
    ],
    "PartWorkbench": [
        "Part_Box",
        "Part_Cylinder",
        "Part_Extrude",
        "Part_Fuse",
        "Part_Cut",
        "Part_Fillet",
    ],
    FALLBACK: [
        "Std_ViewFitAll",
        "Std_ViewIsometric",
        "Std_ViewFront",
        "Std_ViewTop",
    ],
}

# Always appended at the end of the toolbar.
FIXED_ACTIONS = ["Std_Undo", "Std_Redo"]
