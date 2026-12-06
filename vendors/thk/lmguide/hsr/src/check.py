"""Measure the catalogue envelopes and mounting interfaces, S1 per CSV row."""
from runtime.check import Rows, run_measure, cyl_groups, uniq
from runtime.sc import slug

def check(s, sc, out, appearance=True):
    r,b=s.rail,s.block
    names=['Rail']+[f'Block {i+1}' for i in range(s.n_blocks)]
    measured=run_measure(sc,[{'command':'inspect.measure','params':{}}],out,slug(s.code)+'.bodies')[0]
    # Pattern-copy names differ between releases. Identify the rail by its envelope,
    # and blocks by longitudinal order, then measure each body's actual interfaces.
    allb=measured['bodies']
    rail=next(x for x in allb if abs(x['bbox']['max'][2]-r['M1'])<.005 and abs(x['bbox']['min'][2])<.005)
    blocks=sorted([x for x in allb if x is not rail],key=lambda x:x['bbox']['min'][0])
    actual=[rail]+blocks
    bodies=dict(zip(names,actual));R=Rows()
    R.eq('one body per rail and block',len(names),len(allb),'S1 model coding')
    res=run_measure(sc,[{'command':'inspect.measure','params':{}},
        {'command':'model.threads','params':{}}]+
        [{'command':'model.faces','params':{'body':x['name']}} for x in actual],out,slug(s.code))
    for n in names:
        body=bodies[n];bb=body['bbox'];extent=[bb['max'][i]-bb['min'][i] for i in range(3)]
        R.true(n+' closed solid',bool(body.get('closed')), 'S1 envelope')
        R.true(n+' positive solid volume',body.get('volume_mm3',0)>0,'S1 envelope')
        expected=[s.rail_length,r['W1'],r['M1']] if n=='Rail' else [b['L'],b['W'],b['K']]
        for k,w,g in zip(['length','width','height'],expected,extent):
            citation=b['length_source']+' '+b['length_page'] if n!='Rail' and k=='length' else 'S1 '+(r if n=='Rail' else b)['page']
            R.num(n+' '+k+(' '+s.seal if n!='Rail' and k=='length' else ''),w,g,.005,citation)
        if n!='Rail':R.num(n+' mounting height M',b['M'],bb['max'][2],.005,'S1 '+b['page'])
    faces=res[2]['faces'];groups=cyl_groups(faces)
    holes=groups.get(round(r['d1']/2,3),[]);xs=uniq([o[0] for o,a in holes])
    R.eq('rail hole count',s.holes,len(xs),'S1 A1-208')
    if xs:
        R.num('rail end distance E',s.end_distance,xs[0],.005,'S1 A1-208')
        for i,x in enumerate(xs):R.num(f'rail hole {i+1}',s.end_distance+i*r['F'],x,.005,'S1 A1-208')
    R.true('rail counterbore diameter',bool(groups.get(round(r['d2']/2,3))),'S1 A1-193')
    for i,n in enumerate(names[1:]):
        threads=[t for t in res[1]['threads'] if t['body']==bodies[n]['name']]
        if b['hole_d']:
            hs=cyl_groups(res[i+3]['faces']).get(round(b['hole_d']/2,3),[])
            points=[o for o,a in hs]
        else:
            points=[t['axis_point'] for t in threads]
            for t in threads:R.eq(n+' bolt designation',b['S'],t['designation'],'S1 '+b['page'])
        count=6 if b['type'] in ('CA','HA','CB','HB') else 4
        R.eq(n+' mounting hole count',count,len(points),'S1 '+b['page'])
        if points:
            xs=uniq([p[0] for p in points]);ys=uniq([p[2 if b['type']=='YR' else 1] for p in points])
            R.num(n+' pitch C',b['C'],xs[-1]-xs[0],.005,'S1 '+b['page'])
            R.num(n+' pitch B',b['B'],ys[-1]-ys[0],.005,'S1 '+b['page'])
    return R
