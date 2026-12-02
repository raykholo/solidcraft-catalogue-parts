from .pin import parse_build
def scene(code): return parse_build(code)
def views(s):
    return [("", {"target": [s.L/2,0,0], "yaw": -0.6, "pitch": 0.4, "distance": max(50,(s.L+s.B+s.E+s.P)*1.4)})]
