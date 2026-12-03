from . import support

def scene(code): return support.parse_build(code)
def views(part):
    return [('',{'target':[0,0,part.d['B']/2 if 'J' in part.d else 0],'yaw':-.7,'pitch':.45,'distance':part.d['A']*3})]
