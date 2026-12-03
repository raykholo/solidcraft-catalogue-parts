from .chain import parse_build

def scene(code): return parse_build(code)
def views(part):
    length=part.links*part.spec['pitch']
    return [("", {"target":[length/2,0,0],"yaw":-0.7,"pitch":0.6,"distance":length*1.8})]
