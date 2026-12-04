"""Catalogue section, tooth flank and mounting checks for every rack row."""
import math
from runtime.check import Rows,run_measure,cyl_groups,find_key
from runtime.sc import slug
from .rack import LIMIT

def check(s,sc,out):
 r=run_measure(sc,[{'command':'inspect.measure','params':{}},{'command':'model.faces','params':{'body':s.code}},{'command':'model.threads','params':{}},{'command':'document.metadata','params':{}}],out,slug(s.code))
 R=Rows();m=r[0];src=s.section['source']+' '+s.section['page']
 R.eq('one closed body',1,m['body_count'] if m['bodies'][0]['closed'] else 0,src)
 bb=m['bodies'][0]['bbox']
 for i,(name,want) in enumerate([('L',s.L),('W',s.section['W']),('H',s.section['H'])]):R.num(name,want,bb['max'][i]-bb['min'][i],0.005,src)
 faces=r[1]['faces'] if isinstance(r[1],dict) else r[1][0]['faces'];g=cyl_groups(faces)
 # A straight rack flank has its normal inclined by the pressure angle.
 flank=[];tops=[]
 for face in faces:
  n=face.get('plane_normal');pos=face.get('centroid')
  if not n or not pos:continue
  if abs(n[1])<1e-6 and abs(n[0])>1e-6 and abs(n[2])>1e-6:
   angle=math.degrees(math.atan2(abs(n[2]),abs(n[0])))
   if abs(angle-LIMIT['pressure_angle'])<0.01:flank.append((n,pos))
  if abs(abs(n[2])-1)<1e-6 and abs(pos[2]-s.section['H'])<0.005:tops.append(pos)
 R.true('published pressure angle on planar tooth flanks',bool(flank),src)
 pitch=math.pi*s.section['module']
 R.true('pitch-line height h from the quarter-pitch flank intercept',any(abs(((pos[0]-(n[2]/n[0])*(s.section['h']-pos[2]))%pitch)-f*pitch)<0.005 for n,pos in flank for f in (0.25,0.75)),src)
 if len(tops)>1:
  xs=sorted({round(p[0],6) for p in tops})
  distances=[b-a for a,b in zip(xs,xs[1:]) if abs(b-a-pitch)<0.01]
  R.true('at least one complete catalogue tooth pitch',bool(distances),src)
  if distances:R.num('P (rounded published pitch)',s.section['P'],distances[0],0.001,src)
 cylinders=[(f['cylinder']['origin'],f['cylinder']['axis'],f['cylinder']['radius']) for f in faces if f.get('cylinder')]
 for i,x in enumerate(s.holes):
  axis=2 if s.machining=='HT' else 1
  def on_axis(o,a):return abs(abs(a[axis])-1)<1e-6 and abs(o[0]-x)<0.005 and abs(o[1 if axis==2 else 2]-(-s.section['W']/2 if axis==2 else s.section['h']/2))<0.005
  matched=[rad for o,a,rad in cylinders if on_axis(o,a)]
  R.true(f'mounting axis {i+1} at X={x:g}',bool(matched),src)
  if s.machining=='Z':
   for name in ('d1','d2'):R.true(f'hole {i+1} {name}',any(abs(rad-s.section[name]/2)<0.005 for rad in matched),src)
   R.true(f'hole {i+1} counterbore floor Z1',any(f.get('plane_normal') and abs(abs(f['plane_normal'][1])-1)<1e-6 and abs(f['centroid'][0]-x)<0.005 and abs(f['centroid'][1]+s.section['Z1'])<0.005 for f in faces),src)
 threads=r[2]['threads'];expected=[]
 if s.machining in ('HT','ST'):expected += [(f"M{s.section['M']}",s.section['M']*LIMIT['tap_depth_factor']) for _ in s.holes]
 if s.end_thread:expected += [(f'M{s.end_thread}',s.end_thread*LIMIT['end_depth_factor'])]*(2 if s.both else 1)
 R.eq('thread count',len(expected),len(threads),src)
 remaining=list(threads)
 for i,(designation,depth) in enumerate(expected):
  found=next((t for t in remaining if t['designation']==designation and abs(abs(t['end']-t['start'])-depth)<0.005),None)
  R.true(f'thread {i+1} designation and published depth',found is not None,src)
  if found:remaining.remove(found)
 R.eq('part number',s.code,find_key(r[3],'part_number'),'-')
 return R
