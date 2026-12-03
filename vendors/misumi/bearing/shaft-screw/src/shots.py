from .bearing import parse_build
def scene(code): return parse_build(code)
def views(part):
    v=part.row
    size=max(v.get("D",v.get("A",1)),v.get("L",v["B"]))
    return [("",dict(target=[size/2,0,0],yaw=-0.6,pitch=0.45,distance=max(40,size*3))) ]
