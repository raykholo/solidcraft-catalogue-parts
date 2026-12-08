from . import belt

def scene(code):
    return belt.parse_build(code)

def views(part):
    return [("", {"target": [0, 0, part.W/2], "yaw": -0.7, "pitch": 0.5, "distance": float(part.L)*700})]
