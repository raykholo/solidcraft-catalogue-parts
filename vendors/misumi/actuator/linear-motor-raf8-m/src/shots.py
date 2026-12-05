from . import actuator
def scene(code): return actuator.parse_build(code)
def views(s): return [("",{"target":[s.d["L"]/2,0,s.d["H"]/2],"yaw":-0.7,"pitch":0.5,"distance":s.d["L"]*1.7})]
