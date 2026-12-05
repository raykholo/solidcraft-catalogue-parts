"""Measure envelopes, rail counterbores and mounting threads against each cited row."""
from runtime.check import Rows,run_measure,cyl_groups,uniq
from runtime.sc import slug

def check(s,sc,out,appearance=True):
    d=s.d; R=Rows(); cite='S1 '+str(d['page'])
    q=[{'command':'inspect.measure','params':{}},{'command':'model.threads','params':{}}]
    if not s.block_only:q.append({'command':'model.faces','params':{'body':'Rail'}})
    res=run_measure(sc,q,out,slug(s.code)); bodies={b['name']:b for b in res[0]['bodies']}
    R.eq('body count',1 if s.block_only else 2,len(bodies),cite)
    b=bodies['Block']['bbox']
    for label,expected,got in [('block length L1',d['L1'],b['max'][0]-b['min'][0]),('block width W',d['W'],b['max'][1]-b['min'][1]),('assembled height H',d['H'],b['max'][2]),('block clearance H2',d['H2'],b['min'][2])]:R.num(label,expected,got,.005,cite)
    threads=[t for t in res[1]['threads'] if t['body']=='Block']; R.eq('mounting thread count',2 if d['C']==0 else 4,len(threads),cite)
    if threads:
        ys=uniq([t['axis_point'][1] for t in threads]);xs=uniq([t['axis_point'][0] for t in threads])
        R.num('mounting spacing B',d['B'],ys[-1]-ys[0],.005,cite)
        R.num('mounting spacing C',d['C'],xs[-1]-xs[0],.005,cite)
        for t in threads:R.eq('thread designation',d['thread'],t['designation'],cite)
        # Wide tables print G without an effective depth; the model uses an appearance estimate.
        if 'W' not in s.code.split('-')[1]:R.num('thread depth',d['depth'],threads[0]['end']-threads[0]['start'],.01,cite)
    if not s.block_only:
        b=bodies['Rail']['bbox']
        for i,(label,val) in enumerate([('rail length',s.length),('rail width W1',d['W1']),('rail height H1',d['HR'])]):R.num(label,val,b['max'][i]-b['min'][i],.005,cite)
        g=cyl_groups(res[2]['faces']);holes=uniq([o[0] for o,a in g.get(round(d['d']/2,3),[])])
        R.eq('rail hole count',s.holes,len(holes),cite)
        for i,x in enumerate(holes):R.num('rail hole position '+str(i),s.end+i*d['P'],x,.005,cite)
        R.true('counterbore diameter',bool(g.get(round(d['D']/2,3))),cite)
    return R
