"""Check every catalogue row's mounting envelope and bore surfaces."""
from runtime.check import Rows,run_measure,cyl_groups
from runtime.sc import slug
def check(b,sc,out):
    # model.faces needs a body name, so measure first for the names, then ask for each body's faces
    names=[x['name'] for x in run_measure(sc,[{'command':'inspect.measure','params':{}}],out,slug(b.code)+'.bodies')[0]['bodies']]
    r=run_measure(sc,[{'command':'inspect.measure','params':{}}]+[{'command':'model.faces','params':{'body':n}} for n in names],out,slug(b.code))
    m=r[0]
    faces=[f for rep in r[1:] for f in (rep.get('faces',[]) if isinstance(rep,dict) else [g for x in rep for g in x.get('faces',[])])]
    R=Rows(); src=b.source+' '+b.page
    bodies=m['bodies']; expected=3 if b.kind in ('needle','thrust') else 1
    R.eq('closed bodies',expected,sum(bool(x['closed']) for x in bodies),src)
    bbmin=[min(x['bbox']['min'][i] for x in bodies) for i in range(3)]
    bbmax=[max(x['bbox']['max'][i] for x in bodies) for i in range(3)]
    length=b.B+2*b.B1 if b.kind=='needle' else b.B*getattr(b,'count',1)
    for i,want in enumerate([length,b.D,b.D]): R.num('overall extent '+str(i),want,bbmax[i]-bbmin[i],.005,src)
    g=cyl_groups(faces)
    R.true('nominal bore d',round(b.d/2,3) in g,src)
    R.true('outside diameter D',round(b.D/2,3) in g,src)
    if b.kind=='thrust': R.true('housing washer bore D1',round(b.D1/2,3) in g,src)
    if b.kind=='needle':
        for label in ('Lower thrust ring','Upper thrust ring'):
            bs=[x for x in bodies if x.get('name') in (label, label+' '+b.kind)]
            R.num(label+' thickness B1',b.B1,
                  bs[0]['bbox']['max'][0]-bs[0]['bbox']['min'][0] if len(bs)==1 else float('nan'),.005,src)
        R.true('ring bore d1',round(b.d1/2,3) in g,src)
    return R
