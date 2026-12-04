from . import rack
def scene(code): return rack.parse_build(code)
def views(part):
 return [("", {"target": [0,0,0], "yaw": -0.6, "pitch": 0.6, "distance": max(80, part.L*1.5)})]
