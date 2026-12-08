from .support import parse_build
def scene(code):
    return parse_build(code)
def views(part):
    return [("", {"target":[0,part.dims["h"]/2,part.dims["L"]/2],"yaw":-0.7,"pitch":0.45,"distance":part.dims["B"]*3})]
