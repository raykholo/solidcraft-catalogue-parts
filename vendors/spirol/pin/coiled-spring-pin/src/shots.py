"""Views of the generated envelope, never catalogue imagery."""
from .pin import parse_build

def scene(code): return parse_build(code)
def views(part):
    return [('',{'target':[part.L/2,0,0],'yaw':-.6,'pitch':.45,
                 'distance':max(part.L,part.value('od_max'))*2.6})]
