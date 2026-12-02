from . import housing

def scene(code): return housing.parse_build(code)
def views(part):
    d=part.d
    return [('', {'target':[0,d['hc'] if d['shape']=='tee' else 0,d['L']/2], 'yaw':-0.6,'pitch':0.5,'distance':max(d['L'],d['H'],d['fw'])*2.8})]
