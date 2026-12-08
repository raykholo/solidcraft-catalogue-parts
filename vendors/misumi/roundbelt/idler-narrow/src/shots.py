from .idler import parse_build

def scene(code):return parse_build(code)
def views(p):return [('',dict(target=[0,0,0],yaw=-.6,pitch=.45,distance=p.row['D']*3))]
