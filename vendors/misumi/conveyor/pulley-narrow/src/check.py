"""Nominal pulley envelope and bore checks for every table row."""
from runtime.check import Rows,run_measure,cyl_groups
from runtime.sc import slug
def check(s,sc,out):
    v=s.row; replies=run_measure(sc,[dict(command='inspect.measure',params={}),dict(command='model.faces',params=dict(body='Pulley'))],out,slug(s.code))
    r=Rows(); src=v['source']+' '+v['page']; bodies=replies[0]['bodies']
    r.eq('one closed body',1,sum(bool(b['closed']) for b in bodies),src)
    bb=bodies[0]['bbox'];groups=cyl_groups(replies[1]['faces'])
    r.num('total axial length',v['L']+v['ell'],bb['max'][0]-bb['min'][0],.005,src)
    r.num('maximum outside diameter',v['D']+2*v['F'],bb['max'][1]-bb['min'][1],.005,src)
    for key in ['d','D1']:r.true('diameter '+key,round(v[key]/2,3) in groups,src)
    return r
