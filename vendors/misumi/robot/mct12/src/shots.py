"""Screenshot scene and view of a MISUMI single axis robot (tools/shots, tools/preview). X is travel, Y transverse, Z up."""
from . import robot

def scene(code):
    return robot.parse_build(code)

def views(part):
    L, W, H = part.d["L"], part.d["W"], part.d["H"]
    return [("", {"target": [L / 2, 0, H / 2], "yaw": -0.7, "pitch": 0.45, "distance": 1.4 * L + 2 * W})]
