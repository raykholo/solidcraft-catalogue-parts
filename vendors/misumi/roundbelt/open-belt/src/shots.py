from .belt import parse_build, CLOSED

def scene(code): return parse_build(code)
def views(b):
    return [('', {'target':[0,0,0 if CLOSED else b.length/2], 'yaw':-.7, 'pitch':.6, 'distance':b.length*1.2})]
