"""Native generated preview, without manufacturer imagery."""
from . import housing
def scene(code): return housing.parse_build(code)
def views(s):
    return [("", {"target": [s.row['length']/2, 0, s.d['top_h']/2], "yaw": -0.7, "pitch": 0.55, "distance": s.row['length']*1.6})]
