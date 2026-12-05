"""Measure each dimensioned interface of every catalogue bracket row."""
import math
from runtime.check import Rows,run_measure,find_key
from runtime.sc import slug
def check(s,sc,out):
    d=s.d;src=d['source']+' '+d['page'];R=Rows()
    res=run_measure(sc,[{'command':'inspect.measure','params':{}}, {'command':'model.faces','params':{'body':s.code}}, {'command':'model.threads','params':{}}, {'command':'component.metadata','params':{'component':s.code}}, {'command':'document.metadata','params':{}}],out,slug(s.code))
    measure=res[0];body=measure['bodies'][0];bb=body['bbox']
    faces=res[1]['faces'] if isinstance(res[1],dict) else res[1][0]['faces']
    R.eq('one closed body',1,measure['body_count'] if body['closed'] else 0,src)
    for axis,key in enumerate(['F','T','H1']):
        R.num(key+' overall extent',d[key],bb['max'][axis]-bb['min'][axis],0.005,src)
    R.num('base datum',0,bb['min'][2],0.005,src)
    def cylinders(radius,axis):
        return [f['cylinder'] for f in faces if f.get('cylinder') and abs(f['cylinder']['radius']-radius)<0.005 and abs(abs(f['cylinder']['axis'][axis])-1)<1e-6]
    def planes(axis):return [f['centroid'] for f in faces if f.get('plane_normal') and abs(abs(f['plane_normal'][axis])-1)<1e-6]
    pilot=cylinders(d['D']/2,1)
    R.true('pilot bore D H8',bool(pilot),src,'nominal; H8 echoed in metadata')
    R.true('pilot centre X=0 and height h',bool(pilot) and all(abs(c['origin'][0])<0.005 and abs(c['origin'][2]-d['h'])<0.005 for c in pilot),src)
    R.true('web width W',all(any(abs(c[0]-sign*d['W']/2)<0.005 for c in planes(0)) for sign in [-1,1]),src)
    R.true('wing height H2',any(abs(c[2]-d['H2'])<0.005 for c in planes(2)),src)
    R.true('thickness centred about Y=0',all(abs(bb[end][1]-sign*d['T']/2)<0.005 for end,sign in [('min',-1),('max',1)]),src)
    fixing={(round(c['origin'][0],3),round(c['origin'][1],3)) for c in cylinders(d['d1']/2,2)}
    want_fix={(round(sign*d['P']/2,3),0) for sign in [-1,1]}
    R.eq('two base fixing holes d1 on P, centred at T/2',want_fix,fixing,src)
    pitch=d['PCD']/math.sqrt(2) if d['PCD'] else d['C']
    want={(round(sx*pitch/2,3),round(d['h']+sz*pitch/2,3)) for sx in [-1,1] for sz in [-1,1]}
    if d['M']:
        threads=[t for t in res[2]['threads'] if t['designation']==d['M']]
        R.eq('four motor mounting threads '+d['M'],4,len(threads),src)
        positions={(round(t['axis_point'][0],3),round(t['axis_point'][2],3)) for t in threads}
        R.eq('motor mounting pattern PCD or square C',want,positions,src)
        for i,t in enumerate(threads):R.num('through thread length '+str(i+1),d['T'],abs(t['end']-t['start']),0.01,src)
    else:
        holes={(round(c['origin'][0],3),round(c['origin'][2],3)) for c in cylinders(d['V']/2,1)}
        R.eq('four motor clearance holes V on square C',want,holes,src)
        R.eq('no motor mounting threads',0,len(res[2]['threads']),src)
    R.true('published shaft height tolerances echoed',('-'+str(d['h_tol_minus'])+'/+'+str(d['h_tol_plus'])+' mm') in s.description,src)
    R.eq('component part number',s.code,(res[3].get('metadata') or res[3]).get('part_number'),'-')
    R.eq('document part number',s.code,find_key(res[4],'part_number'),'-')
    return R
