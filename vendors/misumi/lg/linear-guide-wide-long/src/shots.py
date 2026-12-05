"""Generated scene; no vendor imagery."""
from .build import parse_build

def scene(code):
    return parse_build(code)

def views(s):
    return [("",dict(target=[max(s.length,s.d['min_length'])/2,0,s.d['H']/2],yaw=-.7,pitch=.5,distance=max(s.length,s.d['L1'])*1.5))]
