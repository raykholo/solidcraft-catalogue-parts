"""Dimension probes adapted from the HIWIN HG check; S1 A1-220..225."""
from runtime.check import Rows, run_measure, cyl_groups, uniq
from runtime.sc import slug
from .build import block_centres

def check(s,sc,out,appearance=True):
 names=(['Rail'] if s.rail_length else [])+[f'Block {i+1}' for i in range(s.n_blocks)]
 cmds=[{'command':'inspect.measure','params':{}},{'command':'model.threads','params':{}}]+[{'command':'model.faces','params':{'body':n}} for n in names]
 res=run_measure(sc,cmds,out,slug(s.code)); bodies={x['name']:x for x in res[0]['bodies']}; R=Rows(); cite='S1 A1-220..225'
 R.eq('body count',len(names),len(bodies),cite)
 R.eq('closed solids',len(names),sum(bool(x.get('closed')) for x in bodies.values()),cite)
 R.eq('closed solids',len(names),sum(bool(x.get('closed')) for x in bodies.values()),cite)
 R.eq('closed solids',len(names),sum(bool(x.get('closed')) for x in bodies.values()),cite)
 R.eq('closed solids',len(names),sum(bool(x.get('closed')) for x in bodies.values()),cite)
 for n,faces in zip(names,res[2:]):
  bb=bodies[n]['bbox']; extent=[bb['max'][i]-bb['min'][i] for i in range(3)]
  R.true(n+' positive volume',bodies[n].get('volume_mm3',0)>0,cite)
  if n=='Rail':
   r=s.rail
   for label,want,got in zip(('length','W1','M1'),(s.rail_length,r['WR'],r['HR']),extent): R.num(n+' '+label,want,got,.005,b['length_source']+' '+b['length_page'] if label.startswith('L ') else cite)
   if s.rail_mount=='R':
    g=cyl_groups(faces['faces']); holes=g.get(round(r['d']/2,3),[]); xs=uniq([o[0] for o,a in holes])
    R.eq('rail holes',s.holes,len(xs),cite)
    R.true('counterbore diameter',bool(g.get(round(r['D']/2,3))),cite)
   else:
    ts=[t for t in res[1]['threads'] if t['body']==n]; xs=uniq([t['axis_point'][0] for t in ts]); R.eq('rail tap count',s.holes,len(ts),cite)
    for t in ts: R.eq('rail bolt thread',r['S'],t['designation'],cite)
   if xs:
    R.num('end distance E',s.end_distance,xs[0],.005,cite)
    if len(xs)>1: R.num('rail pitch F',r['P'],xs[1]-xs[0],.005,cite)
  else:
   b=s.block
   for label,want,got in zip(('L '+s.options['seal'],'W','height'),(b['L'],b['W'],b['H']-b['H1']),extent): R.num(n+' '+label,want,got,.005,b['length_source']+' '+b['length_page'] if label.startswith('L ') else cite)
   R.num(n+' M',b['H'],bb['max'][2],.005,cite)
   if b['hole']=='thread':
    hs=[t for t in res[1]['threads'] if t['body']==n]; xy=[t['axis_point'] for t in hs]
    for t in hs: R.eq(n+' bolt size',b['M'],t['designation'],cite)
   else: xy=[o for o,a in cyl_groups(faces['faces']).get(round(b['hole_d']/2,3),[])]
   R.eq(n+' mounting holes',4 if b['C'] else 2,len(xy),cite)
   if xy:
    R.num(n+' B',b['B'],max(x[1] for x in xy)-min(x[1] for x in xy),.005,cite)
    R.num(n+' C',b['C'],max(x[0] for x in xy)-min(x[0] for x in xy),.005,cite)
 return R
