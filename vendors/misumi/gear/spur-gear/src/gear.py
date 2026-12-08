"""Catalogue-only spur gears; involute flanks derived from module and tooth count."""
from dataclasses import dataclass
from pathlib import Path
import math
import re
from runtime.table import read_csv
DATA=Path(__file__).resolve().parents[1]/'data'
SIZES={r['key']:r for r in read_csv(DATA/'sizes.csv')}
TYPES={r['type']:r for r in read_csv(DATA/'types.csv')}
A={r['name']:float(r['value']) for r in read_csv(DATA/'appearance.csv')}
ERROR='Unsupported gear option: select a published type, module, tooth count, width, shape and bore combination'
class CodeError(ValueError): pass
@dataclass
class Gear:
 code:str
 type:str
 dims:dict
 shape:str
 bore:float
 keyed:bool
 tapped:bool
 material:str
 surface:str
 @property
 def description(self):
  return 'MISUMI Economy spur gear; involute flanks derived from catalogue module, teeth and pressure angle. Root transitions, flank tessellation, keyway and edge treatment (appearance, approximate).'
 @property
 def B(self): return float(self.dims['B'])
 @property
 def height(self): return self.B if self.shape=='A' else float(self.dims['L'])
def parse(code):
 c=code.strip().upper()
 x=re.fullmatch(r'(E-GEA(?:HB[BGS]?|B[BG]?|S|KB[BG]?|KS|HS))(1\.0|1\.5|2\.0|2\.5)-(\d+)-(\d+)-([ABK])-(\d+(?:\.\d+)?)(N?)',c)
 if not x: raise CodeError(ERROR)
 typ,m,z,b,shape,bore,n=x.groups(); t=TYPES.get(typ); r=SIZES.get(f'{m}-{int(z)}-{int(b)}'); d=float(bore)
 if not t or not r or m not in t['modules'].split('|') or shape not in r['shapes']: raise CodeError(ERROR)
 key=t['kind']=='key'; tap=t['kind']=='tap' or key and shape!='A'
 if tap and shape=='A': raise CodeError(ERROR)
 if typ in ('E-GEAHS','E-GEAKS') and r['stainless']=='0': raise CodeError(ERROR)
 if key:
  valid=n=='N' and d.is_integer() and int(r['key_min'])<=d<=int(r['key_max']) and int(r['key_min'])>0
  if m in ('1.0','1.5') and d==9: valid=False
  if tap and d==9: valid=False
  if m=='1.0' and int(z)<19: valid=False
 else:
  valid=not n and (d.is_integer() and int(r['bore_min'])<=d<=int(r['bore_max']) or d==6.35 and r['fractional']=='1')
 if not valid: raise CodeError(ERROR)
 return Gear(c,typ,r,shape,d,key,tap,t['material'],t['surface'])
def values(s):
 r=s.dims
 return {k:float(r[k]) for k in ('module','teeth','B','H','L','l1','l2','M','pitch','tip','root','pressure')} | {'bore':s.bore,'hub':int(s.shape!='A'),'keyed':int(s.keyed),'tapped':int(s.tapped)}
def geometry(v, symbolic=False):
 """Same sampled involute and feature construction for Python and the parametric model.

 No gear/involute command is documented in the repository command inventory.
 Each tooth is a sketch extrusion joined to a root cylinder. The radial bridge
 below the base circle is appearance, never a claimed generated cutter fillet.
 """
 cmds=[]
 def add(c,**p):cmds.append({'command':c,'params':p})
 E=lambda expr:expr.replace('pi',str(math.pi)) if symbolic else eval(expr,{'__builtins__':{}},dict(v,pi=math.pi,sin=math.sin,cos=math.cos,tan=math.tan,atan=math.atan,sqrt=math.sqrt,max=max))
 # SolidCraft expressions use radians and explicit length parameters.
 add('solid.cylinder',diameter=E('root'),height=E('B'),base=[0,0,0],axis='Z',operation='new',body_name='Gear',name='Root blank')
 count=120 if symbolic else int(v['teeth'])
 samples=int(A['flank_samples'])
 rb='(pitch*cos(pressure*pi/180)/2)'; rstart=f'max(root/2,{rb})'
 invp='(tan(pressure*pi/180)-pressure*pi/180)'
 for i in range(count):
  points=[]
  half=f'(pi/(2*teeth)+{invp})'; center=f'({i}*2*pi/teeth)'
  # root bridge is inside the root blank, ensuring a volumetric join.
  for sign,indices in [(-1,range(samples+1)),(1,range(samples,-1,-1))]:
   for j in indices:
    radius=f'({rstart}+(tip/2-{rstart})*{j}/{samples})'
    t=f'sqrt(max(({radius}/{rb})*({radius}/{rb})-1,0))'
    theta=f'({center}+({sign})*({half}-({t}-atan({t}))))'
    if j==0:
     bridge=f'(root/2*(1-{A["root_overlap"]}))'
     p=[E(f'{bridge}*cos({theta})'),E(f'{bridge}*sin({theta})')]
     if sign==-1:points.append(p)
    points.append([E(f'{radius}*cos({theta})'),E(f'{radius}*sin({theta})')])
    if j==0 and sign==1:points.append(p)
  add('sketch.create',plane='XY',name=f'Tooth sketch {i}')
  add('sketch.line',points=points,closed=True)
  add('sketch.finish')
  add('solid.extrude',distance=E('B'),operation='join',targets=['Gear'],name=f'Tooth {i} (appearance, approximate)')
  if symbolic and i>=int(v['teeth']):add('timeline.suppress',feature=f'Tooth {i} (appearance, approximate)',suppressed=True)
 if symbolic or v['hub']:
  add('solid.cylinder',diameter=E('H'),height=E('l1'),base=[0,0,E('B')],axis='Z',operation='join',targets=['Gear'],name='Hub')
  if symbolic and not v['hub']:add('timeline.suppress',feature='Hub',suppressed=True)
 add('solid.cylinder',diameter=E('bore'),height=E('L'),base=[0,0,0],axis='Z',operation='cut',targets=['Gear'],name='Bore')
 if symbolic or v['keyed']:
  add('solid.box',length=E(f'bore*{A["key_width_ratio"]}'),width=E(f'bore*{A["key_depth_ratio"]}+bore/2'),height=E('L'),corner=[E(f'-bore*{A["key_width_ratio"]}/2'),0,0],operation='cut',targets=['Gear'],name='Keyway (appearance, approximate)')
  if symbolic and not v['keyed']:add('timeline.suppress',feature='Keyway (appearance, approximate)',suppressed=True)
 for m in (4,5,6):
  if symbolic or v['tapped'] and v['M']==m:
   add('solid.hole',position=[0,E('H/2'),E('L-l2')],direction=[0,-1,0],thread=f'M{m}',depth=E('(H-bore)/2+1'),targets=['Gear'],name=f'Tap M{m}')
   if symbolic and not(v['tapped'] and v['M']==m):add('timeline.suppress',feature=f'Tap M{m}',suppressed=True)
 return cmds
def parse_build(code):
 s=parse(code)
 cmds=[{'command':'component.create','params':{'name':s.code}}]+geometry(values(s))
 for c in cmds:
  p=c['params']
  if p.get('body_name')=='Gear':p['body_name']=s.code
  if p.get('targets')==['Gear']:p['targets']=[s.code]
 cmds += [{'command':'component.metadata.set','params':{'component':s.code,'part_number':s.code,'description':s.description,'material':s.material+'; '+s.surface}}, {'command':'document.metadata.set','params':{'values':{'part_number':s.code,'description':s.description}}}]
 return s,cmds
