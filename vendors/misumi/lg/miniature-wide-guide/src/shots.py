from .build import parse_build

def scene(code): return parse_build(code)
def views(part):
    return [('', {'target':[part.length/2,0,part.d['H']/2], 'yaw':-0.7,'pitch':0.5,'distance':part.length*1.8})]
