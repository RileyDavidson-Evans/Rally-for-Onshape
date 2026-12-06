"""Detects whether a touchscreen is attached (Qt6 and Qt5)."""

from .qt import QtGui


def has_touchscreen():
    device_cls = getattr(QtGui, "QInputDevice", None)  # Qt6
    if device_cls is not None:
        try:
            touch = device_cls.DeviceType.TouchScreen
            return any(d.type() == touch for d in device_cls.devices())
        except Exception:
            pass
    touch_cls = getattr(QtGui, "QTouchDevice", None)  # Qt5
    if touch_cls is not None:
        try:
            return any(d.type() == touch_cls.TouchScreen for d in touch_cls.devices())
        except Exception:
            pass
    return False
