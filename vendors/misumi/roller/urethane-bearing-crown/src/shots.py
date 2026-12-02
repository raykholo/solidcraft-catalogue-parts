from . import roller
def scene(code): return roller.parse_build(code)
def views(part):
    return [("", {"target": [float(part.row["L"])/2,0,0], "yaw": -.6, "pitch": .6, "distance": max(float(part.row["L"]),float(part.row["D"]))*2.5})]
