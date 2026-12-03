from . import sprocket

def scene(code): return sprocket.parse_build(code)
def views(s): return [('',dict(target=[0,0,s.values['L']/2],yaw=-0.7,pitch=0.6,distance=s.values['Do']*2.8))]
