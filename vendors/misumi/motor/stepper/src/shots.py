from .motor import parse_build
def scene(code): return parse_build(code)
def views(s): return [('', {'target':[0,0,-s.d['length']/2], 'yaw':-0.7,'pitch':0.45,'distance':max(s.d['length'],s.d['width'])*3})]
