from . import bevel
def scene(code): return bevel.parse_build(code)
def views(part):
 return [("", {"target": [0,0,0], "yaw": -0.6, "pitch": 0.6, "distance": max(80, part.row['D']*3)})]
