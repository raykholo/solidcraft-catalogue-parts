"""Rendered preview of the relaxed circular belt."""
from . import belt

def scene(code):
    return belt.parse_build(code)

def views(part):
    return [('', {'target':[0,0,part.width/2], 'yaw':-.7, 'pitch':.6, 'distance':part.length*.8})]
