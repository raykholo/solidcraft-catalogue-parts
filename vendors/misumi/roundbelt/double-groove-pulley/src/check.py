"""Surface checks against catalogue nominal dimensions."""
from runtime.check import Rows,run_measure,cyl_groups
from runtime.sc import slug
def check(p,sc,out):
    replies=run_measure(sc,[dict(command='inspect.measure',params={}),dict(command='model.faces',params={'body':p.code})],out,slug(p.code))
    r=Rows();v=p.values;src=p.row['source']+' '+p.row['page'];b=replies[0]['bodies']
    r.true('Closed pulley body',bool(b) and b[0]['closed'],src)
    if not b:return r
    bb=b[0]['bbox'];r.num('L',v['L'],bb['max'][2]-bb['min'][2],.005,src)
    faces=replies[1]['faces'];g=cyl_groups(faces)
    for key in ('D','D1','bore'):
        r.true(key+' cylindrical diameter',round(v[key]/2,3) in g,src)

    axial=[f for f in faces if f.get('plane_normal') and abs(abs(f['plane_normal'][2])-1)<1e-6]
    zs=[f['centroid'][2] for f in axial]
    r.true('T shoulder',any(abs(z-v['T'])<.005 for z in zs),src)
    cones=[f.get('cone',{}) for f in faces if f.get('cone')]
    tori=[f.get('torus',{}) for f in faces if f.get('torus')]
    if v['groove']:
        r.true('D2 root diameter',v['D2']/2 in [round(float(f['cylinder']['radius']),3) for f in faces if f.get('cylinder')],src)
        r.true('45 degree included flank angle',any(abs(float(c.get('half_angle',0))-3.141592653589793/8)<.005 for c in cones),src)
        rootz=[f['centroid'][2] for f in faces if f.get('cylinder') and abs(f['cylinder']['radius']-v['D2']/2)<.005]
        r.true('W root width',bool(rootz) and any(abs(z-v['T']/2)<.005 for z in rootz),src)
        r.num('h radial depth',v['h'],(v['pd']-v['D2'])/2,.005,src,'Root and pitch relation; pitch is a virtual belt diameter')
    else:
        r.true('R groove radius',any(abs(float(t.get('minor_radius',-1))-v['R'])<.005 for t in tori),src)
        r.true('D2 U groove root',any(abs(2*(float(t.get('major_radius',-1))-float(t.get('minor_radius',-1)))-v['D2'])<.005 for t in tori),src)
    r.num('Pitch diameter relation',v['pd'],v['D2']+2*v['h'],.005,src,'Virtual belt pitch diameter')
    centers=sorted({round(float(t.get('origin',[0,0,0])[2]),3) for t in tori})
    r.true('S groove spacing',any(abs(b-a-v['S'])<.005 for a in centers for b in centers),src)
    r.true('Two groove radii',len(centers)==2,src)
    r.true('1 mm rim end land',any(abs(z-1-v['R'])<.005 for z in centers),src)
    r.num('B hub projection',v['B'],v['L']-v['T'],.005,src)
    if v['tap']:

        axes=[(o,a) for o,a in g.get(round(v['M']/2,3),[]) if abs(a[2])<1e-6]
        r.true('2-M nominal radial taps',len(axes)>=2,src)
        r.true('ell tap offset',all(abs(o[2]-(v['L']-v['ell']))<.005 for o,a in axes) and bool(axes),src)
    return r
