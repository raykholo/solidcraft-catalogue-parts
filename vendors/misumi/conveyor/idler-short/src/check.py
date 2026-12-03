"""Nominal catalogue checks for each ordering row."""
from runtime.check import Rows,run_measure,cyl_groups
from runtime.sc import slug
def check(s,sc,out):
    v=s.row; names=['Shell','Bearing left']+(['Bearing right'] if v['count']==2 else [])
    replies=run_measure(sc,[dict(command='inspect.measure',params={})]+[dict(command='model.faces',params=dict(body=n)) for n in names],out,slug(s.code))
    r=Rows(); src=v['source']+' '+v['page']; bodies={b['name']:b for b in replies[0]['bodies']}
    r.eq('closed bodies',len(names),sum(bool(b['closed']) for b in bodies.values()),src)
    for name,reply in zip(names,replies[1:]):
        bb=bodies[name]['bbox']; groups=cyl_groups(reply['faces'])
        r.num(name+' width',v['L'] if name=='Shell' else v['B'],bb['max'][0]-bb['min'][0],.005,src)
        if name!='Shell':
            for key in ['P','d']: r.true(name+' diameter '+key,round(v[key]/2,3) in groups,src)
            expected=v['offset'] if name=='Bearing left' else v['L']-v['B']
            r.num(name+' axial location',expected,bb['min'][0],.005,src)
    bb=bodies['Shell']['bbox']; r.num('maximum outside diameter',v['D']+2*v['F'],bb['max'][1]-bb['min'][1],.005,src)
    return r
