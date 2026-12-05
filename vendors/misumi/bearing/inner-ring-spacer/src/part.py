"""Catalogue-only ordering and nominal native geometry."""
from pathlib import Path
from dataclasses import dataclass
import re
import math
from runtime.table import read_csv, num
from runtime.metric_thread import thread_designation
DATA=Path(__file__).resolve().parents[1]/'data'
FAMILY=DATA.parent.name
ROWS={r['code']:{k:num(v) for k,v in r.items()} for r in read_csv(DATA/'sizes.csv')}
APPEARANCE={r['name']:num(r['value']) for r in read_csv(DATA/'appearance.csv')}
INVALID='Unsupported ordering code or option'
LENGTH_ERROR='Length must be in the catalogue range in 0.1 mm increments'
class CodeError(ValueError): pass
@dataclass
class Part:
 code: str
 row: dict
 @property
 def L(self): return self.row.get('H',self.row['L'])
 @property
 def D(self): return self.row['D']
 @property
 def bodies(self): return [self.code]
 @property
 def description(self): return self.code+tail(self.row)
def tail(r):
 text='; '+r['material']+'; '+r['surface']
 if FAMILY=='inner-ring-spacer':
  for key in ['D','d','L']:
   text+=f'; {key} tolerance {r[key+"tol_lower"]:+g}/{r[key+"tol_upper"]:+g} mm'
 else:
  text+=f'; thread {r["thread"]}'
  if r['kind']=='R': text+=f'; maximum tightening torque {r["torque"]:g} Nm'
  else: text+=f'; D/d/D1 tolerance -0.5/0 mm; S tolerance +/-0.2 mm; H tolerance +/-{r["Htol"]:g} mm'
 return text+'; unspecified edge breaks, locking-hole depth and friction-ring serrations (appearance, approximate)'
def parse(code):
 code=code.strip().upper();key=code;length=None
 if FAMILY=='inner-ring-spacer':
  m=re.fullmatch(r'(E-CLB[UP][BMS]?)(\d+)-(\d+)-(\d+(?:\.\d+)?)',code)
  if not m: raise CodeError(INVALID)
  key=f'{m[1]}{int(m[2])}-{int(m[3])}';length=float(m[4]);code=key+f'-{length:g}'
 if key not in ROWS: raise CodeError(INVALID)
 r=dict(ROWS[key])
 if length is not None:
  if not r['Lmin']<=length<=r['Lmax'] or abs(length/r['Lstep']-round(length/r['Lstep']))>1e-7: raise CodeError(LENGTH_ERROR)
  r['L']=length
 return Part(code,r)
def commands(s):
 r=s.row;D,d,L=r['D'],r['d'],r['L'];cmds=[]
 def add(c,**kw): cmds.append({'command':c,'params':kw})
 def revolve(name,pts):
  add('sketch.create',name=name+' profile',plane={'origin':[0,0,0],'x_dir':[1,0,0],'y_dir':[0,0,1]})
  add('sketch.line',points=pts,closed=True);add('sketch.finish')
  add('solid.revolve',axis='Z',name=name,body_name=s.code)
 add('component.create',name=s.code)
 if FAMILY=='inner-ring-spacer':
  # Chamfer size is unspecified: small edge breaks are appearance only.
  c=min(APPEARANCE['edge_break'],L/4,(D-d)/8)
  revolve('Ring; edge breaks (appearance, approximate)',[[d/2+c,0],[D/2-c,0],[D/2,c],[D/2,L-c],[D/2-c,L],[d/2+c,L],[d/2,L-c],[d/2,c]])
 else:
  if r['kind']=='R':
   revolve('R nut',[[d/2,0],[r['seat']/2,0],[r['seat']/2,r['relief']],[D/2,r['relief']],[D/2,L],[d/2,L]])
  else:
   # Printed 30 degree bevel runs from D to D1 on the rear face.
   ch=(D-r['D1'])/2*math.tan(math.radians(r['bevel']))
   revolve('Compact nut; friction envelope (appearance, approximate)',[[d/2,0],[r['seat']/2,0],[r['seat']/2,r['H']-L],[D/2,r['H']-L],[D/2,r['H']-ch],[r['D1']/2,r['H']],[d/2,r['H']]])
  height=r['H']
  add('solid.thread',face=[d/2,0,height/2],designation=thread_designation(r['thread']),extent='length',length=height,**{'from':[d/2,0,height]},name='Bore cosmetic thread')
  for i in range(r['slot_count']):
   w,t=r['g'],r['t']
   corner=[-w/2,D/2-t,-1] if i==0 else [-w/2,-D/2-1,-1] if i==1 else [D/2-t,-w/2,-1] if i==2 else [-D/2-1,-w/2,-1]
   add('solid.box',length=w if i<2 else t+1,width=t+1 if i<2 else w,height=height+2,corner=corner,operation='cut',targets=[s.code],name=f'Wrench slot {i+1}')
  if r['kind']=='R':
   for i in range(r['slot_count']):
    a=math.radians(r['azimuth']+i*90)
    add('solid.hole',name=f'Radial locking hole {i+1} (appearance, approximate)',position=[D/2*math.cos(a),D/2*math.sin(a),L/2],direction=[-math.cos(a),-math.sin(a),0],thread=r['lock_m'],depth=(D-d)/2*APPEARANCE['hole_depth_fraction'],targets=[s.code])
 add('component.metadata.set',component=s.code,part_number=s.code,description=s.description,material=r['material']+'; '+r['surface'])
 add('document.metadata.set',values={'part_number':s.code,'description':s.description})
 return cmds
def parse_build(code):
 s=parse(code);return s,commands(s)
