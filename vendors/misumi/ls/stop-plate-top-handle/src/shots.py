from .plate import parse_build
def scene(code): return parse_build(code)
def views(part): return [("", {"target": [0, 10, 15], "yaw": -0.7, "pitch": 0.4, "distance": 150})]
