"""Generated assembly preview, never vendor imagery."""
from . import housing

def scene(code): return housing.parse_build(code)

def views(part):
    return [('',dict(target=[0,0,part.length/2],yaw=-0.7,pitch=0.35,distance=max(part.length*1.8,part.d['F']*3)))]
