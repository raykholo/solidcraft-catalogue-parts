"""Catalogue measurements of every configured row; appearance is never checked."""
from runtime.check import Rows,run_measure,cyl_groups,find_key
from runtime.sc import slug
from . import coupling as co

def _faces(reply):return reply['faces'] if isinstance(reply,dict) else reply[0]['faces']
def check(p,sc,out):
    pre=run_measure(sc,[co.c('inspect.measure')],out,slug(p.code)+'.pre')[0]
    names=[b['name'] for b in pre['bodies']]
    reps=run_measure(sc,[co.c('inspect.measure'),co.c('model.threads'),co.c('document.metadata')]+[co.c('model.faces',body=n) for n in names],out,slug(p.code))
    bodies={b['name']:b for b in reps[0]['bodies']};faces={n:_faces(r) for n,r in zip(names,reps[3:])}
    R=Rows();src=p.row['source']+' '+p.row['page'];v=co.values(p)
    def extent(n,i):b=bodies[n];return b['bbox']['max'][i]-b['bbox']['min'][i]
    def length(n,want,label):R.num(label,want,extent(n,2) if n in bodies else None,0.005,src)
    def dia(n,want,label):
        groups=co_groups(n)
        R.true(label,round(want/2,3) in groups,src)
    def co_groups(n):return cyl_groups(faces.get(n,[]))
    def plane_at(n,z,label):
        zs=[f['centroid'][2] for f in faces.get(n,[]) if f.get('plane_normal') and abs(abs(f['plane_normal'][2])-1)<1e-6]
        R.true(label,any(abs(x-z)<0.005 for x in zs),src)
    R.true('all bodies closed',bool(bodies) and all(b['closed'] for b in bodies.values()),src)
    if co.FAMILY=='keyless-bushing':
        length('Inner sleeve',v['engagement'],'B / internal engagement L2')
        length('Sleeve',v['sleeve_length'],'outer sleeve L2 / B')
        R.num('L1 from flange rear to end',float(p.row['L1']),extent('Sleeve',2) if p.row['type']=='E-MCZ' else v['body_length']-bodies['Front ring']['bbox']['max'][2] if p.row['type'] not in ('E-MLA','E-MLAT') else max(b['bbox']['max'][2] for b in bodies.values()),0.005,src)
        dia('Sleeve',v['od'],'body diameter D');dia('Front ring',v['flange_dia'],'flange diameter D1');dia('Inner sleeve',p.d1,'nominal shaft bore d')
        if p.row['type'] not in ('E-MLA','E-MLAT'):plane_at('Front ring',v['flange_length'],'shoulder L3 - L1')
        # L2/B denote internal engagement. They are recorded in metadata, not
        # misrepresented as certified external faces on an unprinted taper.
        total=max(b['bbox']['max'][2] for b in bodies.values())-min(b['bbox']['min'][2] for b in bodies.values())
        R.num('screw-inclusive width W',v['length'],total,0.005,src)
        screws=[n for n in bodies if n.startswith('Clamp screw ')]
        R.eq('published clamp screw quantity',v['count'],len(screws),src)
        for i in range(int(v['count'])):
            name=f'Supplied screw shank {i+1}'
            length(name,v['screw_length'],'supplied screw length')
            dia(name,v['m_left'],'supplied screw nominal M')
    else:
        hubs=['Coupling','Coupling'] if co.FAMILY=='slit' else ['Left hub','Right hub']
        total=max(b['bbox']['max'][2] for b in bodies.values())-min(b['bbox']['min'][2] for b in bodies.values())
        R.num('overall length L',v['length'],total,0.005,src)
        for side,n,d in zip(['left','right'],hubs,[p.d1,p.d2]):
            dia(n,v['od'],side+' outer diameter D');dia(n,d,side+' nominal bore')
            if p.row.get('LF'):length(n,float(p.row['LF']),side+' LF')
            # Thread axes are exposed in cylindrical hole faces, independently of
            # the cosmetic thread representation.
            m=v['m_'+side];z=v['f'] if side=='left' else v['length']-v['f']
            candidates=[(origin,axis) for group in co_groups(n).values() for origin,axis in group if abs(axis[0])>0.99 or abs(axis[1])>0.99]
            R.true(side+' screw axis at F',any(abs(origin[2]-z)<0.005 for origin,axis in candidates),src)
            if p.row.get('A') or (co.FAMILY=='slit' and v['clamp']):
                R.true(side+' clamp offset '+('G' if co.FAMILY=='slit' else 'A'),any(abs(abs(origin[1])-v['offset_'+side])<0.005 for origin,axis in candidates if abs(axis[0])>0.99),src)
            threadset={t['designation'] for t in reps[1]['threads']}
            if not (co.FAMILY=='jaw' and v['clamp']):R.true(side+f' screw thread M{m:g}',f'M{m:g}' in threadset,src)
        if p.row.get('LP'):length('Spacer (appearance, approximate)',float(p.row['LP']),'LP middle hub length')
        if p.row.get('d3'):dia('Spacer (appearance, approximate)',float(p.row['d3']),'middle bore d3')
    metadata=find_key(reps[2],'description') or ''
    # Every printed internal engagement / supplied screw size is inspectable as
    # metadata; their unprinted radial profile is deliberately not dimension-tested.
    if co.FAMILY=='keyless-bushing':
        for field in ['L1','L2','L3','B','screw_length','M']:
            if p.row.get(field):R.true('published '+field+' metadata',f'{field}={p.row[field]}' in metadata,src)
    R.eq('part number',p.code,find_key(reps[2],'part_number'),'-')
    return R
