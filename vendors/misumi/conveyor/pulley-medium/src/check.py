from runtime.check import Rows,run_measure,cyl_groups
from runtime.sc import slug
def check(s,sc,out):
    rep=run_measure(sc,[dict(command='inspect.measure',params={}),dict(command='model.faces',params=dict(body='Pulley')),dict(command='model.threads',params={})],out,slug(s.code))
    r=Rows(); src='S1 11-080'; v=s.row
    bodies=rep[0]['bodies'];r.eq('one closed pulley',1,sum(bool(b['closed']) for b in bodies),src)
    bb=bodies[0]['bbox']
    r.num('L',v['L'],bb['max'][0]-bb['min'][0],.005,src)
    r.num('D',v['D'],bb['max'][1]-bb['min'][1],.005,src)
    r.true('shaft bore d',round(v['d']/2,3) in cyl_groups(rep[1]['faces']),src)
    threads=rep[2]['threads']; r.eq('four tapped holes',4,len(threads),src)
    r.true('thread M',all(t['designation']=='M'+str(v['M']) for t in threads),src)
    return r
