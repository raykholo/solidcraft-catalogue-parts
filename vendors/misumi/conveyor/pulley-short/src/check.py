"""Nominal pulley envelope and bore checks for every table row."""
from runtime.check import Rows,run_measure,cyl_groups
from runtime.sc import slug
def check(s,sc,out):
    v=s.row; replies=run_measure(sc,[dict(command='inspect.measure',params={}),dict(command='model.faces',params=dict(body='Pulley')),dict(command='model.threads',params={})],out,slug(s.code))
    r=Rows(); src=v['source']+' '+v['page']; bodies=replies[0]['bodies']
    r.eq('one closed body',1,sum(bool(b['closed']) for b in bodies),src)
    bb=bodies[0]['bbox'];groups=cyl_groups(replies[1]['faces'])
    r.num('total axial length',v['L']+v['ell'],bb['max'][0]-bb['min'][0],.005,src)
    r.num('maximum outside diameter',v['D']+2*v['F'],bb['max'][1]-bb['min'][1],.005,src)
    for key in ['d','D1']:r.true('diameter '+key,round(v[key]/2,3) in groups,src)
    faces=replies[1]['faces']
    threads=replies[2]['threads']
    r.eq('two tapped holes',2,len(threads),src)
    r.true('M designation',all(t['designation']=='M'+str(v['M']) for t in threads),src)
    r.true('tap location e1',all(abs(t['axis_point'][0]-v['L']-v['e1'])<.005 for t in threads),src)
    face_at(r,faces,'hub shoulder L',0,v['L'],src)
    if not v['crown']:
        r.true('running diameter D',round(v['D']/2,3) in cyl_groups(faces),src)
        for x in [v['lip'],v['L']-v['lip']]:face_at(r,faces,'T and flange thickness',0,x,src)
    if v.get('keyed',1):
        for y in [-v['b']/2,v['b']/2]:face_at(r,faces,'keyway width b',1,y,src)
        face_at(r,faces,'keyway radial depth t',2,v['d']/2+v['t'],src)
    if v['crown']:
        if v['keyed']:keyed_end(r,faces,0,v['D']/2-v['H'],v['d']/2,v['b'],v['t'],src)
        else:ring_end(r,faces,0,v['D']/2-v['H'],v['d']/2,src,'crown end diameter and H')
    return r
# Nominal dimensions are measured on faces, never on construction parameters.
def planes(faces,axis,value,tol=.005):
    return [f for f in faces if f.get('plane_normal') and abs(abs(f['plane_normal'][axis])-1)<1e-6 and abs(f['centroid'][axis]-value)<tol]
def face_at(r,faces,label,axis,value,src):
    r.true(label,bool(planes(faces,axis,value)),src)
def ring_end(r,faces,x,outer,inner,src,label):
    import math
    area=sum(f.get('area',0) for f in planes(faces,0,x))
    r.num(label,math.pi*(outer*outer-inner*inner),area,.05,src)

def keyed_end(r,faces,x,outer,inner,width,depth,src):
    import math
    # Remove the part of the rectangular keyway lying outside the circular bore.
    a=width/2
    segment=a*math.sqrt(max(0,inner*inner-a*a))+inner*inner*math.asin(min(1,a/inner))
    removed=width*(inner+depth)-segment
    area=sum(f.get('area',0) for f in planes(faces,0,x))
    r.num('crown end diameter and radial H',math.pi*(outer*outer-inner*inner)-removed,area,.05,src)
