from runtime.check import Rows,run_measure
from runtime.sc import slug
def check(b,sc,out):
 m,reply=run_measure(sc,[{'command':'inspect.measure','params':{}},{'command':'model.faces','params':{'body':b.code}}],out,slug(b.code))
 R=Rows();src=f'{b.source} {b.page}';R.eq('one plate',1,m['body_count'],src)
 bb=m['bodies'][0]['bbox']
 for n,axis in [('A',0),('B',1),('T',2)]: R.num(n,getattr(b,n),bb['max'][axis]-bb['min'][axis],.005,src)
 faces=reply['faces'] if isinstance(reply,dict) else reply[0]['faces']
 cyl=[f['cylinder'] for f in faces if f.get('cylinder')]
 centers={(round(c['origin'][0],4),round(c['origin'][1],4)) for c in cyl}
 R.eq('mounting hole count',int(b.holes),len(centers),src)
 for i in range(int(b.holes)//2):
  x=(b.A-b.L)/2+i*b.L/(b.holes/2-1)
  for sign in [-1,1]:
   y=(b.B+sign*b.P)/2
   R.true(f'hole axis {i} {sign}: L and P spacing',any(abs(cx-x)<.005 and abs(cy-y)<.005 for cx,cy in centers),src)
 for c in cyl:R.num('hole diameter d',b.d,2*c['radius'],.005,src)
 zs=[f['centroid'][2] for f in faces if f.get('plane_normal') and abs(f['plane_normal'][2])>.999 and .00001<f['centroid'][2]<b.T-.00001]
 R.num('tooth depth h',b.h,b.T-min(zs) if zs else None,.005,src)
 return R
