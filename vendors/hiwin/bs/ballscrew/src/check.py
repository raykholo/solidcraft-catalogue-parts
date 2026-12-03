"""Measure catalogue geometry; exclude all appearance dimensions."""
import math
from runtime.check import Rows, run_measure, cyl_groups, find_key
from runtime.sc import slug


def check(s,sc,out):
    d=s.d; source=f"S1 p.{d['page']}"
    r=run_measure(sc,[{'command':'inspect.measure','params':{}},
        {'command':'model.faces','params':{'body':'Ball nut'}},
        {'command':'component.metadata','params':{'component':s.code}},
        {'command':'document.metadata','params':{}}],out,slug(s.code))
    R=Rows(); bodies=r[0]['bodies']
    R.eq('Two closed solids',2,sum(bool(b['closed']) for b in bodies),source)
    # Body names can be qualified after insertion; identify shaft by its axial span.
    shaft=next((b for b in bodies if abs(b['bbox']['max'][2]-b['bbox']['min'][2]-s.length)<.005),None)
    nut=next((b for b in bodies if b is not shaft),None)
    R.true('Shaft present',shaft is not None,source); R.true('Nut present',nut is not None,source)
    if shaft:
        bb=shaft['bbox']
        R.num('Shaft total and thread length',s.length,bb['max'][2]-bb['min'][2],.005,'S1 p.39')
        for i in (0,1): R.num(f'Shaft nominal diameter axis {i}',d['d'],bb['max'][i]-bb['min'][i],.005,source)
    if nut:
        bb=nut['bbox']
        R.num('Nut length L',d['L'],bb['max'][2]-bb['min'][2],.005,source)
        for i in (0,1): R.num(f'Flange diameter F axis {i}',d['F'],bb['max'][i]-bb['min'][i],.005,source)
    rep=r[1]; faces=rep['faces'] if isinstance(rep,dict) else rep[0]['faces']
    g=cyl_groups(faces)
    for field,diam in [('pilot D',d['D']),('barrel D-0.1',d['D']-d['body_reduction_min'])]:
        R.true(field,round(diam/2,3) in g,source)
    wanted={(round(d['E']/2*math.cos(math.radians(d['hole_angle']+i*360/d['hole_count'])),3),round(d['E']/2*math.sin(math.radians(d['hole_angle']+i*360/d['hole_count'])),3)) for i in range(int(d['hole_count']))}
    for field in ['X','Y']:
        got={(round(o[0],3),round(o[1],3)) for o,a in g.get(round(d[field]/2,3),[]) if abs(abs(a[2])-1)<1e-6}
        R.eq(f'Six {field} cylinders on BCD E',wanted,got,source)
    # Plane positions relative to the flange face; no nut placement assertion.
    base=min((b['bbox']['min'][2] for b in bodies if b is not shaft),default=0)
    zs=[f['centroid'][2]-base for f in faces if f.get('plane_normal') and abs(abs(f['plane_normal'][2])-1)<1e-6]
    for field,height in [('flange T',d['T']),('counterbore depth Z',d['Z']),('pilot T+S',d['T']+d['S'])]:
        R.true(field,any(abs(z-height)<.005 for z in zs),source)
    R.eq('Part number metadata',s.code,find_key(r[2],'part_number'),'-')
    R.eq('Document part number',s.code,find_key(r[3],'part_number'),'-')
    return R
