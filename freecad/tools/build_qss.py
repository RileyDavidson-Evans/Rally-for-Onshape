"""Regenerate the Rally Dark/Light preference packs from rally_freecad/app_theme.py.

Run from anywhere:  python3 freecad/tools/build_qss.py
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "rally_freecad"))

import app_theme  # noqa: E402  (pure module, no FreeCAD imports)


def packed(hex_color):
    """FreeCAD stores colours as unsigned 0xRRGGBBAA."""
    return int(hex_color.lstrip("#") + "00", 16)


CFG = """<?xml version="1.0" encoding="UTF-8" standalone="no" ?>
<FCParameters>
  <FCParamGroup Name="Root">
    <FCParamGroup Name="BaseApp">
      <FCParamGroup Name="Preferences">
        <FCParamGroup Name="MainWindow">
          <FCText Name="StyleSheet">{name}.qss</FCText>
        </FCParamGroup>
        <FCParamGroup Name="View">
          <FCBool Name="Simple" Value="0"/>
          <FCBool Name="Gradient" Value="1"/>
          <FCBool Name="UseBackgroundColorMid" Value="0"/>
          <FCUInt Name="BackgroundColor2" Value="{top}"/>
          <FCUInt Name="BackgroundColor3" Value="{bottom}"/>
        </FCParamGroup>
        <FCParamGroup Name="Mod">
          <FCParamGroup Name="Rally">
            <FCText Name="AppTheme">freecad</FCText>
            <FCText Name="Theme">{mode}</FCText>
          </FCParamGroup>
        </FCParamGroup>
      </FCParamGroup>
    </FCParamGroup>
  </FCParamGroup>
</FCParameters>
"""

PACKS = {
    "Rally Dark": ("dark", "#27272a", "#09090b"),
    "Rally Light": ("light", "#fafafa", "#e4e4e7"),
}

for name, (mode, top, bottom) in PACKS.items():
    folder = os.path.join(ROOT, "PreferencePacks", name)
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, f"{name}.qss"), "w", encoding="utf-8") as f:
        f.write(app_theme.render(mode))
    with open(os.path.join(folder, f"{name}.cfg"), "w", encoding="utf-8") as f:
        f.write(CFG.format(name=name, mode=mode, top=packed(top), bottom=packed(bottom)))
    print("wrote", folder)
