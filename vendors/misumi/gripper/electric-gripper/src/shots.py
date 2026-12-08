from .gripper import parse_build
def scene(code, **options): return parse_build(code, **options)
def views(part):
    return [("",dict(target=[0,0,part.d['H']/2],yaw=-0.7,pitch=0.45,distance=max(part.d['H'],part.d['L']+part.travel)*2.5))]
