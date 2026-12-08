"""Nominal checks for every cited ordering row; appearance is excluded."""
from runtime.check import Rows,run_measure,cyl_groups
from runtime.sc import slug
def check(s,sc,out):
    v=s.row; names=['Shell','Bearing left','Bearing right']
    replies=run_measure(sc,[dict(command='inspect.measure',params={})]+[dict(command='model.faces',params=dict(body=n)) for n in names],out,slug(s.code))
    r=Rows(); src=v['source']+' '+v['page']; bodies={b['name']:b for b in replies[0]['bodies']}
    r.eq('three closed bodies',3,sum(bool(b['closed']) for b in bodies.values()),src)
    faces=replies[1]['faces'];g=cyl_groups(faces)
    for name,reply in zip(names,replies[1:]):
        bb=bodies[name]['bbox']; groups=cyl_groups(reply['faces'])
        r.num(name+' axial width',v['L']+2*v['lip'] if name=='Shell' else v['B'],bb['max'][0]-bb['min'][0],.005,src)
        for key in (['d1','D1'] if name=='Shell' else ['D1','d']):
            r.true(name+' diameter '+key,round(v[key]/2,3) in groups,src)
        if name!='Shell':r.num(name+' axial position',0 if name=='Bearing left' else v['L']-v['B'],bb['min'][0],.005,src)
    bb=bodies['Shell']['bbox']
    r.num('outside diameter F or D',v['F'] or v['D']+2*v['H'],bb['max'][1]-bb['min'][1],.005,src)
    for x in [v['B'],v['L']-v['B']]:face_at(r,faces,'bearing seat shoulder',0,x,src)
    if v['mode']=='flange':
        for x in [0,v['L']]:face_at(r,faces,'L and flange thickness datum',0,x,src)
        r.true('body diameter D',round(v['D']/2,3) in g,src)
    else:
        for x in [0,v['L']]:ring_end(r,faces,x,v['D']/2,v['D1']/2,src,'end diameter D minus radial H')
    if v['mode']=='groove':
        import math
        radius=v['D']/2-v['Z']
        r.true('groove radial depth Z',round(radius,3) in g,src)
        cylinders=groove_bottom_faces(faces,radius,v['L'])
        r.num('groove bottom width Y',v['Y'],sum(f.get('area',0) for f in cylinders)/(2*math.pi*radius),.005,src)
        # The uninterrupted outer cylinder has length L-X.
        outer=[f for f in faces if f.get('cylinder') and abs(f['cylinder']['radius']-v['D']/2)<.005]
        r.num('groove top width X',v['X'],v['L']-sum(f.get('area',0) for f in outer)/(math.pi*v['D']),.005,src)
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

def groove_bottom_faces(faces,radius,length):
    # Bearing seats can share this radius. Only the centred groove bottom
    # belongs to Y; end seats must not contribute their cylindrical area.
    return [f for f in faces if f.get('cylinder')
            and abs(f['cylinder']['radius']-radius)<.005
            and abs(f['centroid'][0]-length/2)<.005]
