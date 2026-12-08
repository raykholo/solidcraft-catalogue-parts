"""Generated envelope preview; no manufacturer artwork."""
from .build import parse_build
scene=preview=parse_build
def views(part):
    return [('',dict(target=[part.rail_length/2,0,part.block['M']/2],yaw=-.6,pitch=.55,distance=part.rail_length*1.1))]
