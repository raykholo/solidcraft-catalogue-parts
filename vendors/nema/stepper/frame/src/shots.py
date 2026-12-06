from .frame import parse_build

def scene(code): return parse_build(code)

def views(part):
    return [("", dict(target=[0,0,-part.length/2], yaw=-.6, pitch=.5, distance=max(part.length,part.dims["square"])*2.6))]
