"""Default quick actions per context.

A "context" is either ``Sketch`` (a sketch is open for editing) or the
internal name of the active workbench (e.g. ``PartDesignWorkbench``).
Values are FreeCAD command names; unknown or unloaded commands are skipped.
"""

SKETCH = "Sketch"
FALLBACK = "Default"

# Selection kinds for the radial menu (keys share the same settings store).
SEL_SINGLE_FACE = "Selection: single face"
SEL_MULTI_FACE = "Selection: multiple faces"
SEL_SINGLE_EDGE = "Selection: single edge"
SEL_MULTI_EDGE = "Selection: multiple edges"
SEL_VERTICES = "Selection: vertices"
SELECTION_KINDS = (SEL_SINGLE_FACE, SEL_MULTI_FACE, SEL_SINGLE_EDGE, SEL_MULTI_EDGE, SEL_VERTICES)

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
    SEL_SINGLE_FACE: [
        "PartDesign_NewSketch",
        "PartDesign_Pad",
        "PartDesign_Pocket",
        "PartDesign_Thickness",
        "PartDesign_Plane",
    ],
    SEL_MULTI_FACE: [
        "PartDesign_Thickness",
        "PartDesign_Draft",
        "PartDesign_Fillet",
        "PartDesign_Chamfer",
    ],
    SEL_SINGLE_EDGE: [
        "PartDesign_Fillet",
        "PartDesign_Chamfer",
        "PartDesign_Line",
        "Std_Measure",
    ],
    SEL_MULTI_EDGE: [
        "PartDesign_Fillet",
        "PartDesign_Chamfer",
    ],
    SEL_VERTICES: [
        "PartDesign_Point",
        "PartDesign_Plane",
        "Std_Measure",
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
