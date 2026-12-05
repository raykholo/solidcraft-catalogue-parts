"""Check WBK housing envelope, pilots and mounting hole circle."""
import math
from pathlib import Path
from runtime.table import read_csv
from runtime.check import Rows,run_measure,find_key
from runtime.sc import slug

def check(s,sc,out):
    d=s.d;cite='S1 p.27'
    r=run_measure(sc,[dict(command='inspect.measure',params={}),dict(command='model.faces',params={'body':s.code}),dict(command='document.metadata',params={})],out,slug(s.code))
    m=r[0];bb=m['bodies'][0]['bbox'];faces=r[1]['faces'] if isinstance(r[1],dict) else r[1][0]['faces'];R=Rows()
    R.eq('one closed body',1,m['body_count'] if m['bodies'][0]['closed'] else 0,cite)
    for axis,k in enumerate(('A','L','D1')): R.num(k,d[k],bb['max'][axis]-bb['min'][axis],0.005,cite)
    def axes(dia):
        return [f['cylinder']['origin'] for f in faces if f.get('cylinder') and abs(f['cylinder']['radius']-dia/2)<0.001 and abs(abs(f['cylinder']['axis'][1])-1)<0.001]
    for k in ('D','D2'): R.true(k,bool(axes(d[k])),cite)
    R.true('nominal bearing bore d1',bool(axes(d['d1'])),cite)
    want=set()
    for h in read_csv(Path(__file__).resolve().parents[1]/'data/holes.csv'):
        if h['group'] not in ('both','large' if d['d1']>=35 else 'small'): continue
        a=math.radians(float(h['angle']))
        want.add((round(d['W']*math.cos(a)/2,3),round(d['W']*math.sin(a)/2,3)))
    for k in ('X','Y'):
        got={(round(o[0],3),round(o[2],3)) for o in axes(d[k])}
        R.true(f'{len(want)} mounting holes {k} on W',want==got,cite)
    planes=[f['centroid'][1] for f in faces if f.get('plane_normal') and abs(abs(f['plane_normal'][1])-1)<0.001]
    for label,y in [('L1',-d['L']/2+d['L1']),('L2',d['L']/2-d['L2']),('Z',-d['L']/2+d['L1']+d['Z'])]: R.true(label,any(abs(v-y)<0.005 for v in planes),cite)
    R.eq('part number',s.code,find_key(r[2],'part_number'),'-')
    return R
