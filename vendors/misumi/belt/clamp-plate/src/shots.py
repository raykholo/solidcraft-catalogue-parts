from .belt import parse_build
def scene(code):return parse_build(code)
def views(b):return [('',{'target':[b.A/2,b.B/2,b.T/2],'yaw':-.7,'pitch':.6,'distance':b.A*2})]
