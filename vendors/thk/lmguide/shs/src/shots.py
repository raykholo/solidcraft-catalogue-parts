"""Preview camera for the generated envelope; no vendor artwork."""
from .build import parse_build
scene = parse_build
preview = parse_build
def views(s):
 length=s.rail_length or s.block['L']
 return [('',dict(target=[length/2 if s.rail_length else 0,0,s.block['H']/2],yaw=-0.6,pitch=0.55,distance=length*1.2))]
