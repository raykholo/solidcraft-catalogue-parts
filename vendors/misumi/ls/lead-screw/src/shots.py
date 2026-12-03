from . import lead_screw

def scene(code): return lead_screw.parse_build(code)

def views(part):
    return [('', {'target':[part.L/2,0,0], 'yaw':-.7, 'pitch':.45, 'distance':max(120,part.L*2)})]
