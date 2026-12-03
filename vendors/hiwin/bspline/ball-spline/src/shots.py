"""Rendered scene; no vendor images."""
from . import spline

def scene(code):
    return spline.parse_build(code)

def views(part):
    return [("", {"target": [part.length/2, 0, 0], "yaw": -.6, "pitch": .5, "distance": part.length*1.4})]
