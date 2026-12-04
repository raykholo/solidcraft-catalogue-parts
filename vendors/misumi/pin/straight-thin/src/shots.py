"""Rendered catalogue-part views; no manufacturer images."""
from .part import parse_build

def scene(code):
    return parse_build(code)

def views(part):
    extent = max(float(v) for k,v in part.r.items() if k in ('D','L','H') and v)
    length = part.r.get('L',getattr(part,'L',extent))
    return [("", {"target": [length/2,0,0], "yaw": -0.6, "pitch": 0.45, "distance": max(40,extent*2.6)})]
