from .housing import parse_build
def scene(code):return parse_build(code)
def views(s):return [('',{'target':[0,0,s.d['H1']/2],'yaw':-0.7,'pitch':0.3,'distance':max(s.d['F'],s.d['H1'])*2.5})]
