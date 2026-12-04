"""Check published axial envelope, hub and bore; approximate teeth are excluded."""
from runtime.check import Rows,run_measure,cyl_groups,find_key
from runtime.sc import slug
def check(s,sc,out):
 r=run_measure(sc,[{'command':'inspect.measure','params':{}},{'command':'model.faces','params':{'body':s.code}},{'command':'model.threads','params':{}},{'command':'document.metadata','params':{}}],out,slug(s.code))
 R=Rows();m=r[0];R.eq('one closed body',1,m['body_count'] if m['bodies'][0]['closed'] else 0,'S761 08-028')
 bb=m['bodies'][0]['bbox'];R.num('L',s.row['L'],bb['max'][0]-bb['min'][0],0.005,'S761 08-028')
 faces=r[1]['faces'] if isinstance(r[1],dict) else r[1][0]['faces'];g=cyl_groups(faces)
 for name,d in [('bore PH8 nominal',s.bore),('hub H',s.row['H'])]: R.true(name,round(d/2,3) in g,'S761 08-028')
 for station in (0,-s.row['G'],-s.row['L']):
  R.true(f'published axial station X={station:g}',any(f.get('plane_normal') and abs(abs(f['plane_normal'][0])-1)<1e-6 and abs(f['centroid'][0]-station)<0.005 for f in faces),'S761 08-028')
 R.eq('set screw thread count',int(s.tapped),len(r[2]['threads']),'S761 08-028')
 if s.tapped:
  R.true('catalogue set screw designation',all(t['designation']==f"M{s.row['M']}" for t in r[2]['threads']),'S761 08-028')
  R.true('set screw axial position l2',any(abs(abs(a[1])-1)<1e-6 and abs(o[0]+s.row['l2'])<0.005 for points in g.values() for o,a in points),'S761 08-028')
 R.eq('part number',s.code,find_key(r[3],'part_number'),'-')
 return R
