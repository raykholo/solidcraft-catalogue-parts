"""Nominal catalogue checks for each ordering row."""
from runtime.check import Rows,run_measure,cyl_groups
from runtime.sc import slug
def check(s,sc,out):
    v=s.row; names=['Shell','Bearing left']+(['Bearing right'] if v['count']==2 else [])
    replies=run_measure(sc,[dict(command='inspect.measure',params={})]+[dict(command='model.faces',params=dict(body=n)) for n in names],out,slug(s.code))
    r=Rows(); src=v['source']+' '+v['page']; bodies={b['name']:b for b in replies[0]['bodies']}
    r.eq('closed bodies',len(names),sum(bool(b['closed']) for b in bodies.values()),src)
    for name,reply in zip(names,replies[1:]):
        bb=bodies[name]['bbox']; groups=cyl_groups(reply['faces'])
        r.num(name+' width',v['L'] if name=='Shell' else v['B'],bb['max'][0]-bb['min'][0],.005,src)
        if name!='Shell':
            for key in ['P','d']: r.true(name+' diameter '+key,round(v[key]/2,3) in groups,src)
            expected=v['offset'] if name=='Bearing left' else v['L']-v['B']
            r.num(name+' axial location',expected,bb['min'][0],.005,src)
    bb=bodies['Shell']['bbox']; r.num('maximum outside diameter',v['D']+2*v['F'],bb['max'][1]-bb['min'][1],.005,src)
    faces=replies[1]['faces']
    v=s.row; src=v['source']+' '+v['page']
    r.true('shell bore dh',round(v['dh']/2,3) in cyl_groups(faces),src)
    for x in [v['offset']+v['B']]+([v['L']-v['B']] if v['count']==2 else []):face_at(r,faces,'bearing shoulder',0,x,src)
    if v['F']:
        r.true('running diameter D',round(v['D']/2,3) in cyl_groups(faces),src)
        for x in [v['lip'],v['L']-v['lip']]:face_at(r,faces,'T and flange thickness',0,x,src)
    else:
        for x in [0,v['L']]:ring_end(r,faces,x,v['D']/2-v['H'],(v['P'] if v['offset']==0 else v['dh'])/2,src,'crown end diameter and H')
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
