"""Rendered catalogue envelope scene."""
from . import bearing
def scene(code): return bearing.parse_build(code)
def views(b):
    L=b.B+2*b.B1 if b.kind=='needle' else b.B*getattr(b,'count',1)
    return [("", {"target":[L/2,0,0],"yaw":-.6,"pitch":.45,"distance":max(40,max(L,b.D)*2.6)})]
