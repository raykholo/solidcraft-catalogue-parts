"""Screenshot scene and view for a catalogue socket screw."""
from . import screw


def scene(code):
    return screw.parse_build(code)


def views(part):
    extent = part.L + (0 if part.family == "flat-head" else part.height)
    return [("", {"target": [extent / 2, 0, 0], "yaw": -0.7,
                  "pitch": 0.5, "distance": 3 * max(extent, part.A)})]
