"""Measure every tabulated nominal dimension, excluding appearance interpolation."""
from runtime.check import Rows,run_measure,cyl_groups
from runtime.sc import slug
def check(s,sc,out):
    names=['Shell','Bearing left','Bearing right']
    replies=run_measure(sc,[dict(command='inspect.measure',params={})]+[dict(command='model.faces',params=dict(body=n)) for n in names],out,slug(s.code))
    r=Rows(); src='S1 11-080'; v=s.row
    bodies={b['name']:b for b in replies[0]['bodies']}
    r.eq('three closed bodies',3,sum(bool(b['closed']) for b in bodies.values()),src)
    for name,reply in zip(names,replies[1:]):
        bb=bodies[name]['bbox']; groups=cyl_groups(reply['faces'])
        r.num(name+' width',v['L'] if name=='Shell' else v['B'],bb['max'][0]-bb['min'][0],.005,src)
        for key in (['D1','d1'] if name=='Shell' else ['D1','d']):
            r.true(name+' diameter '+key,round(v[key]/2,3) in groups,src)
    bb=bodies['Shell']['bbox']
    r.num('D',v['D'],bb['max'][1]-bb['min'][1],.005,src)
    return r
