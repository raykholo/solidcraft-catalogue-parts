"""Catalogue flange envelope and mounting circle checks."""
from math import sqrt
from runtime.check import Rows,run_measure,find_key
from runtime.sc import slug

def check(s,sc,out):
    d=s.d; cite=f"S1 p.{d['page']}"
    r=run_measure(sc,[dict(command='inspect.measure',params={}),dict(command='model.faces',params={'body':s.code}),dict(command='document.metadata',params={})],out,slug(s.code))
    m=r[0];bb=m['bodies'][0]['bbox'];faces=r[1]['faces'] if isinstance(r[1],dict) else r[1][0]['faces'];R=Rows()
    R.eq('one closed body',1,m['body_count'] if m['bodies'][0]['closed'] else 0,cite)
    for axis,k in enumerate(('A','L','A')): R.num(k,d[k],bb['max'][axis]-bb['min'][axis],0.005,cite)
    def axes(dia):
        return [f['cylinder']['origin'] for f in faces if f.get('cylinder') and abs(f['cylinder']['radius']-dia/2)<0.001 and abs(abs(f['cylinder']['axis'][1])-1)<0.001]
    R.true('nominal bearing bore d1',bool(axes(d['d1'])),cite)
    want={(round(sx*d['PCD']/2,3),round(sz*d['PCD']/2,3)) for sx,sz in ((1,0),(0,1),(-1,0),(0,-1))}
    for k in ('X','Y'):
        got={(round(o[0],3),round(o[2],3)) for o in axes(d[k])}
        R.true(f'four holes {k} on PCD',want==got,cite)
    R.true('pilot D',bool(axes(d['D'])),cite)
    planes=[f['centroid'][1] for f in faces if f.get('plane_normal') and abs(abs(f['plane_normal'][1])-1)<0.001]
    for k in ('H','Z'): R.true(k,any(abs(y-(d['L']/2-d[k]))<0.005 for y in planes),cite)
    flats=[f for f in faces if f.get('plane_normal') and abs(abs(f['plane_normal'][0])-1/sqrt(2))<0.001 and abs(abs(f['plane_normal'][2])-1/sqrt(2))<0.001]
    R.true('four diagonal flats across square B',len(flats)==4 and all(abs(abs(sum(f['plane_normal'][i]*f['centroid'][i] for i in (0,2)))-d['B']/2)<0.005 for f in flats),cite)
    R.eq('part number',s.code,find_key(r[2],'part_number'),'-')
    return R
