"""Native rendered views."""
from . import tube

def scene(code):
    return tube.parse_build(code)

def views(part):
    L = part.row["L"]
    return [("", {"target": [L/2, 0, 0], "yaw": -0.6, "pitch": 0.45, "distance": L*2.6})]
