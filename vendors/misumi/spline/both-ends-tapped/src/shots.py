from .spline import parse_build

def scene(code):
    return parse_build(code)

def views(part):
    return [('', {'target':[part.L/2,0,0], 'yaw':-.6, 'pitch':.4, 'distance':part.L*1.4})]
