"""Measure every catalogue row; appearance defaults are never dimension checked."""
import math
from runtime.check import Rows, run_measure, cyl_groups, find_key
from runtime.sc import slug
from .sprocket import KEYS

def check(s, sc, out):
    r = run_measure(sc, [
        {'command':'inspect.measure','params':{}},
        {'command':'model.faces','params':{'body':s.code}},
        {'command':'model.threads','params':{}},
        {'command':'component.metadata','params':{'component':s.code}},
        {'command':'document.metadata','params':{}}], out, slug(s.code))
    R=Rows(); v=s.values; src=s.row['source']+' '+s.row['page']; bodies=r[0]['bodies']
    R.eq('body count',1,len(bodies),src)
    R.eq('one closed body',1,sum(b['closed'] for b in bodies),src)
    R.num('overall L',v['L'],max(b['bbox']['max'][2] for b in bodies)-min(b['bbox']['min'][2] for b in bodies),0.005,src)
    faces=r[1]['faces'] if isinstance(r[1],dict) else r[1][0]['faces']; g=cyl_groups(faces)
    axial=lambda a: abs(abs(a[2])-1)<1e-6
    for k in ('bore','H','Do','GD'):
        R.true(k+' cylindrical diameter',any(axial(a) and math.hypot(o[0],o[1])<0.005 for o,a in g.get(round(v[k]/2,3),[])),src)
    zs=[f['centroid'][2] for f in faces if f.get('plane_normal') and abs(abs(f['plane_normal'][2])-1)<1e-6]
    R.true('plate thickness',any(abs(z-v['thickness'])<0.005 for z in zs),src)
    if v['GD'] != v['H']:
        R.true('GD relief axial end',any(abs(z-(v['thickness']+v['relief_width']))<0.005 for z in zs),src)
    seats={(round(o[0],4),round(o[1],4)) for o,a in g.get(round(v['roller']/2,3),[]) if axial(a) and math.hypot(o[0],o[1])>v['roller']}
    R.eq('number of roller seats / teeth T',int(v['teeth']),len(seats),src)
    R.true('roller seating diameter',bool(seats),src)
    radii=[math.hypot(*o) for o in seats]
    R.true('printed Dp (catalogue rounding)',bool(radii) and all(abs(2*x-v['Dp'])<0.02 for x in radii),src)
    angles=sorted(math.atan2(y,x)%(2*math.pi) for x,y in seats)
    gaps=[(angles[(i+1)%len(angles)]-a)%(2*math.pi) for i,a in enumerate(angles)]
    R.true('link pitch from neighbouring seat centres',bool(gaps) and all(abs(2*radii[0]*math.sin(a/2)-v['pitch'])<0.005 for a in gaps),src)
    R.true('derived root diameter Dp_theoretical - roller',bool(radii) and all(abs((2*x-v['roller'])-(v['pitch']/math.sin(math.pi/v['teeth'])-v['roller']))<0.005 for x in radii),src)
    if not v['keyed']:
        R.eq('plain S bore has no taps',0,len(r[2]['threads']),src)
    if v['keyed']:
        key=KEYS.get((s.row['family'],s.row['D']))
        if key:
            th=r[2]['threads'];R.eq('two catalogue taps',2,sum(t['designation']==f'M{int(v["msize"])}' for t in th),src)
            xs=[f['centroid'][0] for f in faces if f.get('plane_normal') and abs(abs(f['plane_normal'][0])-1)<1e-6]
            R.true('keyway width b2',all(any(abs(x-sign*v['b2']/2)<0.005 for x in xs) for sign in (-1,1)),src)
            ys=[f['centroid'][1] for f in faces if f.get('plane_normal') and abs(abs(f['plane_normal'][1])-1)<1e-6]
            R.true('keyway depth t2',any(abs(y-v['bore']/2-v['t2'])<0.005 for y in ys),src)
        radial=[(o,a) for entries in g.values() for o,a in entries if abs(a[2])<1e-6 and abs(math.hypot(a[0],a[1])-1)<1e-6]
        axes={tuple(round(abs(x),5) for x in a[:2]) for o,a in radial}
        R.eq('two radial tap axes',2,len(axes),src)
        if len(axes)==2:
            a,b=list(axes);R.num('tap separation cosine magnitude (120 degrees)',abs(math.cos(math.radians(v['tap_angle_deg']))),abs(a[0]*b[0]+a[1]*b[1]),0.0001,src)
        if v['ell']:
            R.true('tap centre at L - ell',bool(radial) and all(abs(o[2]-(v['L']-v['ell']))<0.005 for o,a in radial),src)
    R.eq('component part number',s.code,find_key(r[3],'part_number'),'-')
    R.eq('document part number',s.code,find_key(r[4],'part_number'),'-')
    return R
