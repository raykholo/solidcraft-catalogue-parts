"""Measure only catalogue dimensions, never the approximate thread form or radii."""
from runtime.check import Rows, run_measure
from runtime.sc import slug
from .lead_screw import holes, parameters

def check(s,sc,out):
    r=run_measure(sc,[
        {'command':'inspect.measure','params':{}},
        {'command':'model.faces','params':{'body':s.code}},
        {'command':'component.metadata','params':{'component':s.code}},
    ],out,slug(s.code))
    R=Rows();m=r[0];ref='S2 p.374 / 03-077' if s.shape else 'S1 p.361-372'
    R.eq('one closed body',1,m['body_count'] if m['bodies'][0]['closed'] else 0,ref)
    bb=m['bodies'][0]['bbox']
    R.num('overall length L1' if s.shape else 'overall length L',s.L,bb['max'][0]-bb['min'][0],.005,ref)
    fs=r[1]['faces'] if isinstance(r[1],dict) else r[1][0]['faces']
    cs=[f['cylinder'] for f in fs if f.get('cylinder')]
    def cylinder(dia,axis):
        return [c for c in cs if abs(c['radius']-dia/2)<.005 and abs(abs(c['axis'][axis])-1)<1e-6]
    def planes(axis,value):
        return [f for f in fs if f.get('plane_normal') and abs(abs(f['plane_normal'][axis])-1)<1e-6 and abs(f['centroid'][axis]-value)<.005]
    x=0
    for i,(diameter,length) in enumerate(s.segments):
        if not (s.shape=='C' and i==0):
            R.true(f'segment {i+1} nominal diameter',bool(cylinder(diameter,0)),ref)
        x+=length
        R.true(f'segment {i+1} end plane at X={x:g}',bool(planes(0,x)),ref)
    if s.shape:
        for i,(y,z) in enumerate(holes(s)):
            R.true(f'mounting hole {i+1} K and PCD position',any(abs(c['origin'][1]-y)<.005 and abs(c['origin'][2]-z)<.005 for c in cylinder(s.d['K'],0)),ref)
        if s.shape in ('N','G'):
            width=s.d['D'] if s.shape=='N' else s.d['W']
            R.num('flange flat spacing',width,bb['max'][1]-bb['min'][1],.005,ref+' W or D')
        if s.shape=='C':
            diagonal=[]
            for f in fs:
                n=f.get('plane_normal')
                if n and abs(n[0])<1e-6 and abs(abs(n[1])-2**-.5)<1e-6 and abs(abs(n[2])-2**-.5)<1e-6:
                    diagonal.append(abs(sum(a*b for a,b in zip(n,f['centroid']))))
            R.true('square side spacing W1',len(diagonal)>=4 and all(abs(v-s.d['W1']/2)<.005 for v in diagonal),ref)
    if s.keyway:
        p=parameters(s)
        R.true('keyway depth t1',bool(planes(2,p['key_z'])),'S1 p.363 t1')
        R.true('keyway nominal width b1',bool(planes(1,p['key_w']/2)) and bool(planes(1,-p['key_w']/2)),'S1 p.363 b1')
        ends=cylinder(p['key_w'],2)
        R.true('keyway C and J locate the inner round end',any(abs(c['origin'][0]-(p['key_x']+p['key_w']/2))<.005 for c in ends),'S1 p.368-370 C J')
        if p['key_round']:
            R.true('keyway outer round end',any(abs(c['origin'][0]-(s.L-p['key_j']-p['key_w']/2))<.005 for c in ends),'S1 p.368-370 C J')
    if s.support:
        p=parameters(s)
        R.true('retaining groove root diameter',bool(cylinder(p['groove_d'],0)),'S1 p.366 e')
        for value in (p['groove_x'],p['groove_x']+p['groove_w']):
            R.true('retaining groove axial boundary',bool(planes(0,value)),'S1 p.366 B m')
        if p['collar']:
            R.true('support shoulder collar diameter',bool(cylinder(p['collar_d'],0)),'S1 p.366 diameter 18')
            R.true('support shoulder collar length',bool(planes(0,p['main_x']+p['main_l']+p['collar_l'])),'S1 p.366 length 1')
    R.eq('part number metadata',s.code,(r[2].get('metadata') or r[2]).get('part_number'),'-')
    return R
