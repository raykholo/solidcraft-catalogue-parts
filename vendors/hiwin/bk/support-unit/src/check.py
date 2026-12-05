"""Check catalogue mounting envelope and cylindrical hole axes, excluding appearance."""
from runtime.check import Rows, run_measure, find_key
from runtime.sc import slug

def check(s, sc, out):
    d=s.d; cite=f"S1 p.{d['page']}"
    r=run_measure(sc, [dict(command='inspect.measure',params={}),dict(command='model.faces',params={'body':s.code}),dict(command='document.metadata',params={})],out,slug(s.code))
    m=r[0]; bb=m['bodies'][0]['bbox']; faces=r[1]['faces'] if isinstance(r[1],dict) else r[1][0]['faces']
    R=Rows()
    R.eq('one closed body',1,m['body_count'] if m['bodies'][0]['closed'] else 0,cite)
    for axis,k in enumerate(('B','L','H')):
        R.num(k,d[k],bb['max'][axis]-bb['min'][axis],0.005,cite)
    def axes(diameter, axis):
        return [f['cylinder']['origin'] for f in faces if f.get('cylinder') and abs(f['cylinder']['radius']-diameter/2)<0.001 and abs(abs(f['cylinder']['axis'][axis])-1)<0.001]
    xplanes=[f['centroid'][0] for f in faces if f.get('plane_normal') and abs(abs(f['plane_normal'][0])-1)<0.001]
    zplanes=[f['centroid'][2] for f in faces if f.get('plane_normal') and abs(abs(f['plane_normal'][2])-1)<0.001]
    centre=(bb['min'][0]+bb['max'][0])/2
    R.true('raised housing width B1',all(any(abs(x-(centre+sign*d['B1']/2))<0.005 for x in xplanes) for sign in (-1,1)),cite)
    R.true('shoulder height H1',any(abs(z-bb['min'][2]-d['H1'])<0.005 for z in zplanes),cite)
    bore=axes(d['d1'],1)
    R.true('nominal bearing bore d1',bool(bore),cite)
    R.true('shaft centre h and b',bool(bore) and all(abs(o[2]-bb['min'][2]-d['h'])<0.005 and abs(o[0]-bb['min'][0]-d['b'])<0.005 for o in bore),cite)
    for k in ('X','Y'):
        got={(round(o[0],3),round(o[1],3)) for o in axes(d[k],2)}
        R.true(f'four mounting {k} diameters across P',len(got)==4 and all(abs(abs(x)-d['P']/2)<0.005 for x,y in got),cite)
    floor=[f['centroid'][2] for f in faces if f.get('plane_normal') and abs(abs(f['plane_normal'][2])-1)<0.001]
    R.true('counterbore depth Z from shoulder H1',any(abs(z-(d['H1']-d['Z']))<0.005 for z in floor),cite)
    want_face={(round(sx*d['P']/2,3),round(d['h']+sz*d['E'],3)) for sx in (-1,1) for sz in (-1,0)}
    got={(round(o[0],3),round(o[2],3)) for o in axes(d['d2'],1)}
    R.true('four face mounting holes d2',want_face==got,cite)
    R.eq('part number',s.code,find_key(r[2],'part_number'),'-')
    return R
