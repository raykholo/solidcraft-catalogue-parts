"""Independent measured checks against the selected catalogue rows.

Appearance features are never checked against invented dimensions. Manufacturing
limit columns are kept for provenance and used as limits, not as nominal promises.
"""
from runtime.check import Rows, run_measure, find_key
from runtime.sc import slug


def check(b,sc,out):
    res=run_measure(sc,[{'command':'inspect.measure','params':{}},
        {'command':'model.faces','params':{'body':b.code}},
        {'command':'model.threads','params':{}},
        {'command':'component.metadata','params':{'component':b.code}},
        {'command':'document.metadata','params':{}}],out,slug(b.code))
    m=res[0]; body=m['bodies'][0];bb=body['bbox'];r=b.row
    fs=res[1]['faces'] if isinstance(res[1],dict) else res[1][0]['faces']
    R=Rows();cite=r['source']+' '+r['page'];thcite=b.thread['source']+' '+b.thread['page']
    R.eq('one body',1,m['body_count'],cite)
    R.true('closed solid',body['closed'],cite)
    R.num('length datum: overall for flat/set; underhead for cap/button',b.end,bb['max'][0]-bb['min'][0],.005,cite)
    diameter=float(b.thread['D_max']) if b.family=='set' else b.A
    R.num('head or body outside diameter',diameter,bb['max'][1]-bb['min'][1],.005,cite)
    R.num('axis symmetry diameter',diameter,bb['max'][2]-bb['min'][2],.005,cite)
    cylinders=[f['cylinder'] for f in fs if f.get('cylinder')]
    axial=[c for c in cylinders if abs(abs(c['axis'][0])-1)<1e-6]
    R.true('thread major cylinder within Table M-2 limits',any(float(b.thread['D_min'])-.005<=2*c['radius']<=float(b.thread['D_max'])+.005 for c in axial),thcite)
    if b.family!='set':
        R.true('body diameter within printed body limits',any(float(r.get('D_min',b.d))-.005<=2*c['radius']<=float(r.get('D_max',b.d))+.005 for c in axial),cite)
    planes=[f for f in fs if f.get('plane_normal')]
    axial_planes=[f['centroid'][0] for f in planes if abs(abs(f['plane_normal'][0])-1)<1e-6]
    last=max(float(pair.split(':')[0]) for pair in r['engagement'].split('|')) if b.family=='set' else 0
    if not (b.family=='set' and b.drive=='TORXPLUS' and b.L<=last):
        R.true('socket engagement floor',any(abs(x-(b.end-b.T))<.005 for x in axial_planes),cite)
    if b.drive=='HEX':
        sides=[f for f in planes if abs(f['plane_normal'][0])<1e-6 and f['centroid'][0]>b.end-b.T-.005]
        offsets=[abs(sum(a*z for a,z in zip(f['plane_normal'][1:],f['centroid'][1:]))) for f in sides]
        R.true('hex socket across flats J',sum(abs(x-float(r['J'])/2)<.005 for x in offsets)>=6,cite)
    # A and I are published reference dimensions. The lobe contour and a short
    # set-screw depth remain appearance, approximate and receive no dimension check.
    if b.family in ('socket-head','button-head'):
        R.true('head bearing plane',any(abs(x-b.L)<.005 for x in axial_planes),cite)
        R.num('head height H',b.H,bb['max'][0]-b.L,.005,cite)
    if b.grip:
        # The annular major/body diameter step is measured independently.
        step=next((x for x in axial_planes if abs(x-(b.L-float(b.grip['LG_max'])))<.005),None)
        measured=None if step is None else b.L-step
        citeg=b.grip['source']+' '+b.grip['page']
        R.num('grip length LG from major/body transition',float(b.grip['LG_max']),measured,.005,citeg)
        R.true('body length is at least LB minimum',measured is not None and measured>=float(b.grip['LB_min'])-.005,citeg)
    threads=res[2].get('threads',[]) if isinstance(res[2],dict) else res[2]
    R.true('one cosmetic thread with catalogue coarse designation',len(threads)==1 and find_key(threads[0],'designation')==b.designation,thcite)
    if threads:
        got=threads[0]['end']-threads[0]['start']
        R.num('complete thread extent',b.tl,float(got) if got is not None else -1,.005,thcite if not b.grip else b.grip['page'])
    R.eq('part number',b.code,find_key(res[3],'part_number'),'-')
    R.eq('document part number',b.code,find_key(res[4],'part_number'),'-')
    return R
