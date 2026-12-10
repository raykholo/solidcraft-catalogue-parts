"""Measure nominal turned surfaces and clamp holes; never certify appearance."""
import math
from runtime.check import Rows,run_measure,cyl_groups
from runtime.sc import slug
def check(p,sc,out):
    replies=run_measure(sc,[dict(command='inspect.measure',params={}),dict(command='model.faces',params={'body':p.code})],out,slug(p.code))
    r=Rows();v=p.values;src=p.row['source']+' '+p.row['page'];b=replies[0]['bodies']
    r.eq('closed pulley body',1,sum(x['closed'] for x in b if x.get('name')==p.code),src)
    if not b:return r
    bb=b[0]['bbox'];r.num('L',v['L'],bb['max'][2]-bb['min'][2],.005,src)
    faces=replies[1]['faces'];g=cyl_groups(faces)
    for key in ('D','D1','bore'):
        r.true(key+' nominal cylindrical diameter',any(abs(abs(a[2])-1)<1e-6 for o,a in g.get(round(v[key]/2,3),[])),src)
    z=[f['centroid'][2] for f in faces if f.get('plane_normal') and abs(abs(f['plane_normal'][2])-1)<1e-6]
    r.true('T shoulder',any(abs(x-v['T'])<.005 for x in z),src)
    for key in ('d1','d2'):
        axes=[o for o,a in g.get(round(v[key]/2,3),[]) if abs(abs(a[1])-1)<1e-6]
        r.true(key+' two clamp hole axes at X and L-ell',all(any(abs(o[0]-s*v['X'])<.005 and abs(o[2]-(v['L']-v['ell']))<.005 for o in axes) for s in (-1,1)),src)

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
        r.true('60 degree included tangent flanks',any(abs(float(c.get('half_angle',0))-3.141592653589793/6)<.005 for c in cones),src)
    r.num('Pitch diameter relation',v['pd'],v['D2']+2*v['h'],.005,src,'Virtual belt pitch diameter')
    normals=[(f.get('plane_normal'),f.get('centroid')) for f in faces if f.get('plane_normal')]
    ys=[c[1] for n,c in normals if abs(abs(n[1])-1)<1e-6]
    r.true('1 mm clamp split',any(abs(y-.5)<.005 for y in ys) and any(abs(y+.5)<.005 for y in ys),src)
    r.true('M nominal tap diameter',round(v['M']/2,3) in g,src)
    return r
