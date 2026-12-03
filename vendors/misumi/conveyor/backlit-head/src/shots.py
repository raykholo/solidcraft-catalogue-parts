"""Conveyor preview scene."""
from . import conveyor
def scene(code): return conveyor.parse_build(code)
def views(part):
    return [("", {"target": [part.d["L"] / 2, 0, 0], "yaw": -0.7, "pitch": 0.45, "distance": part.d["L"] * 1.6})]
