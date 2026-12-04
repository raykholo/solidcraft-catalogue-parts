"""Native insert preview scene."""
from .insert import parse_build
def scene(code): return parse_build(code)
def views(part):
 r=part.row
 return [("", {"target":[float(r['L'])/2,0,0],"yaw":-.6,"pitch":.45,"distance":40})]
