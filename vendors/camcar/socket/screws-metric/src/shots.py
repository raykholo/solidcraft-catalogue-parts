"""Original generated screw preview; no vendor artwork."""
from . import screw

def scene(code):return screw.parse_build(code)

def views(part):
    return [('',{'target':[part.end/2,0,0],'yaw':-.6,'pitch':.4,'distance':max(part.end,part.A)*1.8})]
