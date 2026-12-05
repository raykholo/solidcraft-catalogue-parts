from .indicator import parse_build

def scene(code):
    return parse_build(code)

def views(part):
    return [("", {"target": [0, 6, 12], "yaw": -0.6, "pitch": 0.6, "distance": 120})]
