from .bearing import parse_build

def scene(code):
    return parse_build(code)

def views(part):
    return [('', dict(target=[0, 0, part.B/2], yaw=-.6, pitch=.5, distance=max(30, (part.D1 or part.D)*2.6)))]
