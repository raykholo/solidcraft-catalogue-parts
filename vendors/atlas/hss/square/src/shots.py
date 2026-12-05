"""Rendered views of the generated section."""
from .section import parse_build

def scene(code): return parse_build(code)
def views(s):
    return [("", {"target":[s.length/2,0,0],"yaw":-0.7,"pitch":0.5,"distance":max(s.length,s.w,s.h)*1.8}),
            ("end", {"target":[0,0,0],"yaw":-1.5708,"pitch":0,"distance":max(s.w,s.h)*2.6})]
