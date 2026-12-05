"""Frame the fixed-length pin's revolved X-axis profile."""
from .pin import parse_build, profile

scene = preview = parse_build


def views(part):
    points = profile(part.dims)
    start = min(p[0] for p in points)
    end = max(p[0] for p in points)
    diameter = 2*max(abs(p[1]) for p in points)
    return [('', dict(target=[(start+end)/2, 0, 0], yaw=-0.7, pitch=0.4,
                      distance=max(2*(end-start), 3*diameter)))]
