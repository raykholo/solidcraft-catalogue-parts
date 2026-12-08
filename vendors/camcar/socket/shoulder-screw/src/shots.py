from .screw import parse_build

def scene(code): return parse_build(code)

def views(part):
    v=part.dims; total=v['length']+v['e']+v['hh']
    return [("", {"target":[0,0,total/2], "yaw":0.6, "pitch":0.5, "distance":max(20,total*1.8)})]
