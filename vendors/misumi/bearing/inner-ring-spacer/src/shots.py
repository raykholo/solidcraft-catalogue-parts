from .part import parse_build
def scene(code): return parse_build(code)
def views(s): return [("", {"target":[0,0,s.L/2],"yaw":-0.6,"pitch":0.6,"distance":max(s.D,s.L)*3})]
