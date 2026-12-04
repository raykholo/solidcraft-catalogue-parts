from runtime.check import Rows, run_measure
from runtime.sc import slug
def check(b,sc,out):
 m,replies=run_measure(sc,[{'command':'inspect.measure','params':{}},{'command':'model.faces','params':{'body':b.code}}],out,slug(b.code))
 R=Rows();src=f'{b.source} {b.page}'
 R.eq('one belt body',1,m['body_count'],src)
 bb=m['bodies'][0]['bbox']
 for label,want,axis in [('length',b.length,0),('total thickness',b.thickness,1),('width',b.width,2)]: R.num(label,want,bb['max'][axis]-bb['min'][axis],.005,src)
 faces=replies['faces'] if isinstance(replies,dict) else replies[0]['faces']
 tips=[f for f in faces if f.get('plane_normal') and abs(f['plane_normal'][1])>.999 and abs(f['centroid'][1])<1e-6]
 R.eq('tooth count',b.teeth,len(tips),src)
 roots=[f['centroid'][1] for f in faces if f.get('plane_normal') and abs(f['plane_normal'][1])>.999 and 0<f['centroid'][1]<b.thickness-1e-6]
 R.num('tooth height',b.tooth_height,b.thickness-sum(roots)/len(roots) if roots else None,.005,src)
 return R
