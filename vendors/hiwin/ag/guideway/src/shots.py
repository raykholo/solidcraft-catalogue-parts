"""Rendered views of the generated part only."""
from . import build
scene = build.parse_build
preview = build.parse_build

def views(part):
    return [('', dict(target=[0, 0, part.block['H']/2], yaw=-0.6, pitch=0.6,
                      distance=max(part.x_length,part.y_length)*1.5))]
