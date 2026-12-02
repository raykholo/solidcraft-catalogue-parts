from .coupling import parse_build

def scene(code):return parse_build(code)

def views(p):return [("",dict(target=[0,0,p.L/2],yaw=-0.6,pitch=0.6,distance=max(p.D,p.L)*2.5))]
