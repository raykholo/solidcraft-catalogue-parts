"""Inspect independent rail and block bounds, holes, threads and perpendicularity."""
from runtime.check import Rows, run_measure, cyl_groups, uniq
from runtime.sc import slug
from . import catalogue as cat

def check(s, sc, out, appearance=True):
    res=run_measure(sc,[dict(command='inspect.measure',params={}),dict(command='model.threads',params={})],out,slug(s.code))
    raw=res[0]['bodies']
    names={name:next((x['name'] for x in raw if x['name']==name or x['name'].endswith('/'+name)),name)
           for name in ('Rail X','Rail Y','Block')}
    bodies={name:next(x for x in raw if x['name']==actual) for name,actual in names.items()}
    faces=run_measure(sc,[dict(command='model.faces',params=dict(body=names['Rail X'])),
                          dict(command='model.faces',params=dict(body=names['Rail Y']))],out,slug(s.code)+'.faces')
    res+=faces
    R=Rows(); b=s.block; r=cat.RAILS[s.model[2:4]]
    R.eq('body count',3,len(raw),'S1 p.210')
    for i,(axis,length,mount) in enumerate([('X',s.x_length,s.x_mount),('Y',s.y_length,s.y_mount)]):
        name='Rail '+axis; bb=bodies[name]['bbox']; top=axis=='Y'; ai=1 if top else 0
        lo=[-b['WR']/2,-length/2,b['H']-b['HR']] if top else [-length/2,-b['WR']/2,0]
        hi=[b['WR']/2,length/2,b['H']] if top else [length/2,b['WR']/2,b['HR']]
        for j in range(3):
            R.num(name+' minimum '+str(j),lo[j],bb['min'][j],.005,'S1 p.210')
            R.num(name+' maximum '+str(j),hi[j],bb['max'][j],.005,'S1 p.210')
        n=round((length-2*r['Es'])/r['P'])+1
        if mount=='R':
            g=cyl_groups(res[2+i]['faces'])
            pts=uniq([o[ai] for o,a in g.get(round(b['d']/2,3),[])])
            cb=uniq([o[ai] for o,a in g.get(round(b['D']/2,3),[])])
            R.eq(name+' through diameter d / hole count',n,len(pts),'S1 p.210')
            R.eq(name+' counterbore diameter D / hole count',n,len(cb),'S1 p.210')
            floor=(b['H']-b['HR']+b['h']) if top else b['HR']-b['h']
            floors=[f for f in res[2+i]['faces'] if f.get('plane_normal') and abs(abs(f['plane_normal'][2])-1)<1e-6 and abs(f['centroid'][2]-floor)<.005]
            R.eq(name+' counterbore depth h',n,len(floors),'S1 p.210')
        else:
            ts=[t for t in res[1]['threads'] if t['body']==names[name]]
            R.eq(name+' tapped hole count',n,len(ts),'S1 p.43,204')
            pts=uniq([t['axis_point'][ai] for t in ts])
            for t in ts:
                R.eq(name+' thread',cat.TAPPED[s.model[2:4]]['S'],t['designation'],'S1 p.43')
                R.num(name+' thread depth',cat.TAPPED[s.model[2:4]]['hT'],abs(t['end']-t['start']),.01,'S1 p.43')
        for j,p in enumerate(pts):
            R.num(name+' hole position '+str(j),-length/2+r['Es']+j*r['P'],p,.005,'S1 p.209')
        R.eq(name+' mounting positions',n,len(pts),'S1 p.209')
    bb=bodies['Block']['bbox']
    for j in (0,1):
        R.num('Block L1 axis '+str(j),b['L1'],bb['max'][j]-bb['min'][j],.005,'S1 p.210')
    R.num('Block lower clearance H1',b['H1'],bb['min'][2],.005,'S1 p.210')
    R.num('Block upper clearance H1',b['H1'],b['H']-bb['max'][2],.005,'S1 p.210')
    ts=[t for t in res[1]['threads'] if t['body']==names['Block']]
    R.eq('Block mounting thread count',10 if s.model.endswith('H') else 4,len(ts),'S1 p.210 2x5 / 2x2')
    for t in ts:
        R.eq('Block thread',b['M'],t['designation'],'S1 p.210')
        R.num('Block thread depth l',b['l'],abs(t['end']-t['start']),.01,'S1 p.210')
    for axis,normal_idx,coord_idx in [('X',1,0),('Y',0,1)]:
        group=[t for t in ts if abs(abs(t['axis'][normal_idx])-1)<1e-6]
        expected=[(-b['B']/2,b['C4']),(b['B']/2,b['C4'])]
        if s.model.endswith('H'):
            expected += [(0,b['C4']),(-b['C']/2,b['C1']),(b['C']/2,b['C1'])]
        if axis=='Y':expected=[(-x,b['H']-z) for x,z in expected]
        actual=sorted((round(t['axis_point'][coord_idx],3),round(t['axis_point'][2],3)) for t in group)
        R.eq('Block '+axis+' B/C/C1/C4 mounting positions',
             sorted((round(x,3),round(z,3)) for x,z in expected),actual,'S1 p.210')
    return R
