"""Geometric checks of every catalogue model and every interface CSV row.

Appearance outlines are excluded; checks use measured thread/cylinder axes,
blind-hole floors, nominal body envelopes and the labelled total jaw travel.
"""
from runtime.check import Rows, run_measure
from runtime.sc import slug

def _faces(reply):
    return reply['faces'] if isinstance(reply,dict) else reply[0]['faces']
def check(s,sc,out):
    owners=['housing']+(['carrier'] if s.rotary else [])+(['left','right'] if s.moving else [])
    result=run_measure(sc,[{'command':'inspect.measure','params':{}},{'command':'model.threads','params':{}}],out,slug(s.code)+('-open' if s.opened else '')+'.overview')
    m=result[0];threads=result[1]['threads'];R=Rows();cite='S1 '+s.d['page'];d=s.d
    def measured_body(owner):
        wanted=s.body(owner)
        return next((b for b in m['bodies'] if b['name']==wanted or b['name'].endswith('/'+wanted) or b['name'].endswith(' / '+wanted)),None)
    bodies={owner:measured_body(owner) for owner in owners}
    present=[owner for owner in owners if bodies[owner]]
    replies=run_measure(sc,[{'command':'model.faces','params':{'body':bodies[owner]['name']}} for owner in present],out,slug(s.code)+('-open' if s.opened else '')+'.faces') if present else []
    faces={owner:[] for owner in owners}
    faces.update({owner:_faces(reply) for owner,reply in zip(present,replies)})
    R.eq('Closed body count',len(owners),len([b for b in m['bodies'] if b['closed']]),cite)
    for owner in owners:R.true('Named body '+s.body(owner),bodies[owner] is not None,cite)
    body=bodies['housing'];bb=body['bbox'] if body else None
    for i,k in enumerate(('L','W')):R.num('Housing '+k,d[k],bb['max'][i]-bb['min'][i] if bb else None,0.005,cite)
    R.num('Cable end H above tool datum',d['H'],bb['max'][2] if bb else None,0.005,cite)
    if s.rotary:
        cb=bodies['carrier'];cb=cb['bbox'] if cb else None
        if d['carrier_diameter']:R.num('Rotary carrier diameter',d['carrier_diameter'],cb['max'][0]-cb['min'][0] if cb else None,0.005,cite)
        R.num('Rotary carrier upper plane',d['carrier_top'],cb['max'][2] if cb else None,0.005,cite)
        R.num('Rotary carrier axis X',d['tool_offset_x'],(cb['max'][0]+cb['min'][0])/2 if cb else None,0.005,cite)
    if s.moving:
        for owner in ['left','right']:
            b=bodies[owner];jbb=b['bbox'] if b else None
            R.num(owner+' finger mounting face Z',0,jbb['min'][2] if jbb else None,0.005,cite)
        # For each moving interface, axis location below proves the endpoint at
        # +/- stroke/2 relative to its tabulated datum. No jaw outline is checked.
    for h in s.holes:
        ix='XYZ'.index(h['axis']);xyz=s.point(h);ff=faces[h['owner']]
        def transverse(point):return all(abs(point[j]-xyz[j])<0.01 for j in range(3) if j!=ix)
        source=h['source']+' '+h['page'];label=h['label']
        if h['thread']:
            # SolidCraft writes pipe threads with a space (G 1/8); the catalogue writes G1/8.
            matches=[t for t in threads if t['designation'].replace(' ','')==h['thread'].replace(' ','') and abs(abs(t['axis'][ix])-1)<1e-6 and transverse(t['axis_point'])]
            R.true(label+' thread and axis',bool(matches),source)
            R.true(label+' effective depth',any(abs(abs(t['end']-t['start'])-h['depth'])<0.01 for t in matches),source)
        else:
            cylinders=[f['cylinder'] for f in ff if f.get('cylinder') and abs(f['cylinder']['radius']-h['diameter']/2)<0.005 and abs(abs(f['cylinder']['axis'][ix])-1)<1e-6 and transverse(f['cylinder']['origin'])]
            R.true(label+' diameter and axis',bool(cylinders),source)
        # Blind hole floors: ignore through holes, whose depth is the envelope.
        sign=h['inward']
        floor=xyz[ix]+sign*h['depth']
        if h['depth']<d['W'] or h['axis']!='Y':
            R.true(label+' blind floor',any(f.get('plane_normal') and abs(abs(f['plane_normal'][ix])-1)<1e-6 and abs(f['centroid'][ix]-floor)<0.01 and all(abs(f['centroid'][j]-xyz[j])<0.02 for j in range(3) if j!=ix) for f in ff),source)
        if h['counterbore']:
            R.true(label+' counterbore diameter',any(f.get('cylinder') and transverse(f['cylinder']['origin']) and abs(f['cylinder']['radius']-h['counterbore']/2)<0.005 for f in ff),source)
            R.true(label+' counterbore floor',any(f.get('plane_normal') and abs(abs(f['plane_normal'][ix])-1)<1e-6 and abs(f['centroid'][ix]-(xyz[ix]+sign*h['counterbore_depth']))<0.01 for f in ff),source)
        if h['owner'] in ('left','right'):
            axispoint=matches[0]['axis_point'] if h['thread'] and matches else cylinders[0]['origin'] if not h['thread'] and cylinders else None
            R.num(label+' total-travel endpoint',(-1 if h['owner']=='left' else 1)*s.travel/2,axispoint[0]-h['x'] if axispoint else None,0.005,source,'Measured interface axis; outline is appearance only')
    return R
