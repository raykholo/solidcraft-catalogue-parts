from .screw import parse_build
def scene(code): return parse_build(code)
def views(p): return [('',{'target':[p.length*12.7,0,0],'yaw':-0.7,'pitch':0.45,'distance':p.length*60})]
