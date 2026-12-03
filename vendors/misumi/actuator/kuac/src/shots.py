from .actuator import parse_build
def scene(code): return parse_build(code)
def views(s): return [("", {"target": [0,s.d["L"]/2,s.d["H"]/2], "yaw": -0.7, "pitch": 0.5, "distance": s.d["total"]*2})]
