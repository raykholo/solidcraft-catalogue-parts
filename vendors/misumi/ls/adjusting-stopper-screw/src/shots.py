from . import screw

def scene(code): return screw.parse_build(code)
def views(part): return [('',{'target':[0,0,part.d['L']/2],'yaw':-.7,'pitch':.45,'distance':part.d['L']*2})]
