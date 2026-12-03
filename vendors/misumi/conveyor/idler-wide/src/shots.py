from . import roller
def scene(code): return roller.parse_build(code)
def views(part): return [("",dict(target=[part.row['L']/2,0,0],yaw=-.7,pitch=.5,distance=part.row['L']*3))]
