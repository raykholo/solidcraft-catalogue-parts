from .part import parse_build
def scene(code):return parse_build(code)
def views(p):return [('',dict(target=[0,0,p.values['L']/2],yaw=-.7,pitch=.6,distance=p.values['D1']*2))]
