from .roller import parse_build
from vendors.misumi.roller.support import pieces, bounds

def scene(code):
    return parse_build(code)

def views(part):
    extents = [bounds(p) for p in pieces(part) if p.kind != 'ball']
    lo = [min(b[0][i] for b in extents) for i in range(3)]
    hi = [max(b[1][i] for b in extents) for i in range(3)]
    return [("", dict(target=[(a+b)/2 for a,b in zip(lo,hi)],yaw=-.6,pitch=.6,distance=max(b-a for a,b in zip(lo,hi))*2.5))]
