from .key import parse_build

def scene(code): return parse_build(code)
def views(part): return [("", {"target": [0, 0, 0], "yaw": -0.6, "pitch": 0.4, "distance": part.length * 2})]
