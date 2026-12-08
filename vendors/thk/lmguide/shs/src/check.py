"""Measure catalogue envelopes and mounting interfaces, excluding approximate outline details."""
from runtime.check import Rows, run_measure, cyl_groups, uniq
from runtime.sc import slug

def check(s, sc, out, appearance=True):
 names=['Rail'] if s.kind=='set' else []
 names += [f'Block {i+1}' for i in range(s.n_blocks)]
 cmds=[{'command':'inspect.measure','params':{}},{'command':'model.threads','params':{}}]
 if s.kind=='set': cmds.append({'command':'model.faces','params':{'body':'Rail'}})
 res=run_measure(sc,cmds,out,slug(s.code)); bodies={b['name']:b for b in res[0]['bodies']}; threads=res[1]['threads']; R=Rows()
 R.eq('body count',len(names),len(bodies),'S1 model coding')
 for name in names:
  body=bodies[name]; box=body['bbox']; lo=box['min']; hi=box['max']
  R.true(name+' closed solid',body['closed'],'-')
  R.true(name+' positive solid volume',body.get('volume_mm3',0)>0,'-')
  if name=='Rail':
   r=s.rail
   for title,ex,got in [('length',s.rail_length,hi[0]-lo[0]),('W1',r['WR'],hi[1]-lo[1]),('M1',r['HR'],hi[2]-lo[2])]:R.num('rail '+title,ex,got,.005,'S1 A1-99/104')
   if s.rail_mount=='R':
    g=cyl_groups(res[2]['faces']); xs=uniq([o[0] for o,a in g.get(round(r['d']/2,3),[])])
    R.eq('rail counterbores',s.holes,len(g.get(round(r['D']/2,3),[])),'S1 A1-99')
   else:
    tt=[t for t in threads if t['body']=='Rail']; xs=uniq([t['axis_point'][0] for t in tt])
    R.true('rail tap size',all(t['designation']==r['S'] for t in tt),'S1 A1-105')
   R.eq('rail holes',s.holes,len(xs),'S1 A1-104')
   for i,x in enumerate(xs):R.num(f'rail hole {i+1}',s.end_distance+i*r['P'],x,.005,'S1 A1-104 F/G/g')
  else:
   b=s.block
   for title,ex,got in [('W',b['W'],hi[1]-lo[1]),('M',b['H'],hi[2])]:R.num(name+' '+title,ex,got,.005,'S1 '+b['page'])
   R.num(name+' L ('+b['symbol']+')',b['L'],hi[0]-lo[0],.005,b['L_source']+' '+b['L_page'])
   tt=[t for t in threads if t['body']==name]; R.eq(name+' mounting threads',4,len(tt),'S1 '+b['page'])
   if tt:
    xs=uniq([t['axis_point'][0] for t in tt]); ys=uniq([t['axis_point'][1] for t in tt])
    R.num(name+' B',b['B'],ys[-1]-ys[0],.005,'S1 '+b['page']);R.num(name+' C',b['C'],xs[-1]-xs[0],.005,'S1 '+b['page'])
    R.true(name+' bolt designation',all(t['designation']==b['M'] for t in tt),'S1 '+b['page'])
 return R
