"""Screenshot scene and view of a MISUMI electric cylinder (tools/shots, tools/preview). Axis Z, front face at Z=0."""
from . import cylinder

def scene(code):
    return cylinder.parse_build(code)

def views(part):
    n = part.length
    return [("", {"target": [0, 0, -n / 2], "yaw": -0.7, "pitch": 0.45, "distance": 1.6 * n + 120})]
