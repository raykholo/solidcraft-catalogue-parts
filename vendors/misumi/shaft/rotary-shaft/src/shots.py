from .shaft import parse_build
scene = parse_build

def views(part):
    return [('', {'target':[(part.xmin+part.xmax)/2,0,0], 'yaw':-.6, 'pitch':.4, 'distance':(part.xmax-part.xmin)*1.4})]
