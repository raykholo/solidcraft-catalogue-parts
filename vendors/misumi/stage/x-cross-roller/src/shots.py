"""Original model views; never manufacturer imagery."""
from . import stage
def scene(code): return stage.parse_build(code)
def views(s):
    target=[0,0,s.d["table_bottom"]+s.d["width"]/2] if s.vertical else [0,0,s.d["height"]/2]
    return [("", {"target":target,"yaw":-.7,"pitch":.55,"distance":s.d["width"]*4})]
