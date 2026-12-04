from . import follower

def scene(code): return follower.parse_build(code)
def views(s):
    return [("",dict(target=[s.B1/2,0,0],yaw=-.6,pitch=.6,distance=max(s.D,s.L)*3))]
