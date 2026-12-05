"""Independent geometry measurements against each cited ordering row."""
import math
from runtime.check import Rows, run_measure, cyl_groups, find_key
from runtime.sc import slug
from runtime.metric_thread import thread_designation
from .part import FAMILY

def check(s,sc,out):
 r=s.row;src=r['source']+' '+r['page'];R=Rows()
 replies=run_measure(sc,[{'command':'inspect.measure','params':{}},{'command':'model.faces','params':{'body':s.code}},{'command':'model.threads','params':{}},{'command':'document.metadata','params':{}}],out,slug(s.code))
 bodies=replies[0]['bodies'];fs=replies[1]['faces'];ts=replies[2]['threads']
 R.eq('closed body count',1,sum(b['closed'] for b in bodies),src)
 b=next(b for b in bodies if b['name']==s.code)
 R.num('overall width',s.L,b['bbox']['max'][2]-b['bbox']['min'][2],.005,src)
 for key in ['D','d']:
  R.true(key+' cylindrical diameter',round(r[key]/2,3) in cyl_groups(fs),src)
 def plane(axis,value):
  return any(f.get('plane_normal') and abs(abs(f['plane_normal'][axis])-1)<1e-6 and abs(f['centroid'][axis]-value)<.005 for f in fs)
 if FAMILY=='inner-ring-spacer':
  R.eq('no threads',0,len(ts),src)
  R.true('length selection',r['Lmin']<=r['L']<=r['Lmax'] and abs(r['L']/r['Lstep']-round(r['L']/r['Lstep']))<1e-7,src)
  R.true('tolerance metadata',all(k+' tolerance' in s.description for k in ['D','d','L']),src)
 else:
  R.eq('bore thread',1,sum(thread_designation(t['designation'])==thread_designation(r['thread']) for t in ts),src)
  for axis in [0,1]:
   for sign in [-1,1]:
    R.true('slot width '+str(axis)+str(sign),plane(axis,sign*r['g']/2),src)
    R.true('slot depth '+str(axis)+str(sign),plane(axis,sign*(r['D']/2-r['t'])),src)
  R.true('seat diameter',round(r['seat']/2,3) in cyl_groups(fs),src)
  if r['kind']=='R':
   R.true('rear relief',plane(2,r['relief']),src)
   R.eq('four radial locking threads',4,sum(thread_designation(t['designation'])==thread_designation(r['lock_m']) for t in ts),src)
   axes=[f['cylinder']['axis'] for f in fs if f.get('cylinder') and abs(f['cylinder']['axis'][2])<1e-6]
   R.true('radial locking axes at 45 degrees',len(axes)>=4 and all(abs(abs(a[0])-abs(a[1]))<1e-6 for a in axes),src)
  else:
   R.true('nut width h',plane(2,r['H']-r['L']),src)
   ch=(r['D']-r['D1'])/2*math.tan(math.radians(r['bevel']))
   centers=[f['centroid'][2] for f in fs if f.get('cylinder') and abs(f['cylinder']['radius']-r['D']/2)<.0005]
   R.true('D1 and 30 degree bevel from cylindrical wall extent',any(abs(2*z-(2*r['H']-r['L']-ch))<.005 for z in centers),src)
 R.eq('description',s.description,find_key(replies[3],'description'),'-')
 R.eq('part number',s.code,find_key(replies[3],'part_number'),'-')
 return R
