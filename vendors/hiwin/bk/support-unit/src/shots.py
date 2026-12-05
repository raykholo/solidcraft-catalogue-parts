"""Rendered catalogue-envelope view."""
from .housing import parse_build

def scene(code):
    return parse_build(code)

def views(s):
    return [('', dict(target=[0,0,s.d['H']/2], yaw=-0.7, pitch=0.45, distance=s.d['B']*2.5))]
