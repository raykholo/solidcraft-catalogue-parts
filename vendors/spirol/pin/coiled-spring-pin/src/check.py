"""Check every drawn dimension; undrawn limits are checked as cited data outputs."""
import math
from runtime.check import Rows, run_measure, find_key, cyl_groups
from runtime.sc import slug
from .pin import DIMENSIONS, g

def check(b, sc, out):
    r=run_measure(sc,[{'command':'inspect.measure','params':{}},
        {'command':'model.faces','params':{'body':b.code}},
        {'command':'document.metadata','params':{}},
        {'command':'inspect.measure','params':{'items':[{'type':'face','body':b.code,'point':[x,0,0]} for x in [0,b.L]]}}],out,slug(b.code))
    R=Rows();body=r[0]['bodies'][0];box=body['bbox'];cite='S1 '+b.row['page']
    R.eq('one closed body',1,r[0]['body_count'] if body['closed'] else 0,cite)
    D,B,C,L=b.value('od_max'),b.value('chamfer_diameter_max'),b.value('chamfer_length_ref'),b.L
    for axis,expected in enumerate([L,D,D]):
        R.num(f'envelope extent {axis}',expected,box['max'][axis]-box['min'][axis],.005,cite)
    faces=r[1]['faces'] if isinstance(r[1],dict) else r[1][0]['faces']
    R.true('outside cylindrical radius D maximum',round(D/2,3) in cyl_groups(faces),cite)
    caps=[f for f in faces if f.get('plane_normal') and abs(abs(f['plane_normal'][0])-1)<1e-6]
    R.eq('two end caps',2,len(caps),cite)
    for i,f in enumerate(r[3]['items']):
        R.num(f'end cap B diameter {i} (derived from area)',B,2*math.sqrt(f['area_mm2']/math.pi),.005,cite)
    # With D and B checked independently, the volume uniquely checks the
    # reference C used by the two straight conical envelopes.
    volume=math.pi*(D*D/4*(L-2*C)+2*C/12*(D*D+D*B+B*B))
    R.num('conical envelope volume (derived)',volume,body['volume_mm3'],max(.000001,volume*.00001),cite)
    got_C=(math.pi*D*D*L/4-body['volume_mm3'])/(math.pi*(D*D/2-(D*D+D*B+B*B)/6))
    R.num('reference chamfer C in straight envelope',C,got_C,.005,cite)
    for key in DIMENSIONS:
        R.eq(key+' cited data output (mm)',g(b.value(key)),find_key(r[2],key),cite)
    R.eq('length cited output',g(L),find_key(r[2],'length'),'S1 '+b.length_row['page'])
    R.eq('part number or special selection',b.code,find_key(r[2],'part_number'),'S1 p.13 / p.20')
    return R
