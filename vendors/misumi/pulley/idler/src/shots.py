from .idler import parse_build

def scene(code):
    return parse_build(code)

def views(part):
    return [('', dict(target=[0, 0, part.W/2], yaw=-.6, pitch=.6, distance=part.F*2.4))]
