from .gear import parse_build

def scene(code): return parse_build(code)
def views(s):
 return [('',dict(target=[0,0,s.height/2],yaw=-0.6,pitch=0.7,distance=float(s.dims['tip'])*2.5))]
