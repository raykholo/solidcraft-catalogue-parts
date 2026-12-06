from .fastener import parse_build

def scene(code):return parse_build(code)
def views(b):return [('',{'target':[b.end/2,0,0],'yaw':-.6,'pitch':.4,'distance':max(b.end,b.d*2)*1.8})]
