"""Key definitions for the floating numpad (mirrors Rally's keyboardConstants)."""

from collections import namedtuple

# kind: "text" inserts value, "backspace", "clear", "key" sends a Qt key name.
Key = namedtuple("Key", "label value kind role")


def text(label, value=None, role="key"):
    return Key(label, label if value is None else value, "text", role)


NUMBERS = [
    [text("7"), text("8"), text("9"), text("+", " + ")],
    [text("4"), text("5"), text("6"), text("−", " - ")],
    [text("1"), text("2"), text("3"), text("×", " * ")],
    [text("0"), text("."), Key("⌫", "", "backspace", "key"), text("/", " / ")],
]

UNITS = [
    [text("mm", " mm"), text("cm", " cm"), text("m", " m")],
    [text("in", " in"), text("ft", " ft"), text("µm", " um")],
    [text("°", " °"), text("rad", " rad"), text("%", "%")],
]

FUNCTIONS = [
    [text("sin", "sin("), text("cos", "cos("), text("tan", "tan(")],
    [text("√", "sqrt("), text("π", "pi"), text("^", "^")],
    [text("(", "("), text(")", ")"), text("=", "=")],
]

PAGES = [("123", NUMBERS), ("Units", UNITS), ("f(x)", FUNCTIONS)]

COMMAND_ROW = [
    Key("Clear", "", "clear", "key"),
    Key("Tab", "Key_Tab", "key", "key"),
    Key("Esc", "Key_Escape", "key", "key"),
    Key("Enter", "Key_Return", "key", "primary"),
]
