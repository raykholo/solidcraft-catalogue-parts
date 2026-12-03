"""Rendered assembly views for the catalogue preview."""
from . import conveyor

def scene(code):
    return conveyor.parse_build(code)

def views(part):
    return [("", {"target": [part.L / 2, 0, 0], "yaw": -0.7,
                  "pitch": 0.45, "distance": max(part.L * 1.5, part.B * 3)})]
