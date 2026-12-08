"""Designation-selected REYHER dimensions; appearance choices stay isolated."""
from dataclasses import dataclass
from pathlib import Path
import math,re
from runtime.metric_thread import COARSE_PITCH
def designation(d):
    # SolidCraft knows coarse pitches up to M64; above that the ISO 261 pitch is given explicitly.
    return f"M{d:g}" if d <= 64 else f"M{d:g}x{COARSE_PITCH[d]:g}"
from runtime.table import read_csv
DATA=Path(__file__).resolve().parents[1]/'data'
APP={r['name']:float(r['value']) for r in read_csv(DATA/'appearance.csv')}
LENGTHS=[float(r['length']) for r in read_csv(DATA/'lengths.csv')]
TABLE={}
for r in read_csv(DATA/'fasteners.csv'):
 TABLE[(r['system'],r['family'],float(r['d']))]=r
for r in read_csv(DATA/'washers.csv'):
 TABLE[(r['system'],'7089',float(r['d']))]=dict(r,family='7089',A=r['d2'],S=0,B=0)
ALIASES={'912':'4762','933':'4017','934':'4032','125':'7089'}
ERROR='No catalogue configuration: use ISO 4762/7380/10642/4017 M<size>x<length>, ISO 4032 M<size>, or ISO 7089 <size>; unsupported size, length or suffix'
class CodeError(ValueError):pass
@dataclass
class Part:
 code:str
 system:str
 family:str
 d:float
 L:float
 suffix:str
 row:dict
 @property
 def key(self):return f'{self.system}-{self.family}-{self.d:g}'
 @property
 def description(self):return f'{self.code}: dimensions per REYHER Technical Information; socket depth, crown, bore and omitted edge details (appearance, approximate). Property class/material suffix is metadata only.'
 @property
 def end(self):return self.L if self.family in ('10642','4032','7089') else self.L+float(self.row['H'])
 @property
 def tl(self):
  shoulder=self.L-float(self.row['H']) if self.family=='10642' else self.L
  return min(shoulder,float(self.row['B'])) if float(self.row['B']) else shoulder

def parse(code):
 c=code.strip().upper()
 m=re.fullmatch(r'(ISO|DIN)\s+(\d+(?:-1)?)\s+M?(\d+(?:\.\d+)?)(?:X(\d+(?:\.\d+)?))?(?:-(8\.8|10\.9|12\.9|A2|A4))?',c)
 if not m:raise CodeError(ERROR)
 system,f,d,l,suffix=m.groups();f='7380' if f=='7380-1' and system=='ISO' else f
 if system=='DIN':f=ALIASES.get(f,'')
 d=float(d);r=TABLE.get((system,f,d))
 if r is None or (f in ('4032','7089')) != (l is None):raise CodeError(ERROR)
 L=float(l) if l else float(r['H'])
 if l and (L not in LENGTHS or (f=='10642' and L<=float(r['H']))):raise CodeError(ERROR)
 return Part(c,system,f,d,L,suffix or '',r)

def all_parts():
 for (sys,f,d),r in TABLE.items():
  std=f if sys=='ISO' else next(k for k,v in ALIASES.items() if v==f)
  for L in LENGTHS if f not in ('4032','7089') else [None]:
   c=f'{sys} {std} M{d:g}'+(f'x{L:g}' if L else '')
   try:yield parse(c)
   except CodeError:pass

def parameters(b):
 r=b.row
 return dict(D=b.d,A=float(r['A']),H=float(r['H']),S=float(r['S']),B=float(r['B']),T=float(r['H'])*APP['socket_depth_ratio'],bore=float(r.get('d1',b.d*APP['bore_ratio'])))

def geometry(f,v,body='Fastener'):
 """Revolve and hex recess construction adapted from camcar/socket/screws-metric/src/screw.py.

 Numeric and expression streams use the same topology for parametric parity.
 """
 symbolic=isinstance(v['D'],str)
 def e(expr):
  if symbolic:return re.sub(r'\b[A-Za-z_]+\b',lambda m:v.get(m[0],m[0]),expr)
  return eval(expr,{'__builtins__':{},'min':min,'sqrt':math.sqrt},v)
 cmds=[]
 def add(c,**p):cmds.append(dict(command=c,params=p))
 def polygon(s,offset,height,op='new',name='Hexagon'):
  add('sketch.create',plane='YZ',offset=e(offset),name=name+' sketch')
  add('sketch.line',points=[[e(f'{s}/sqrt(3)*{math.cos(i*math.pi/3):.16g}'),e(f'{s}/sqrt(3)*{math.sin(i*math.pi/3):.16g}')] for i in range(6)],closed=True)
  add('sketch.finish');p=dict(distance=e(height),operation=op,name=name)
  if op=='new':p['body_name']=body
  else:p['targets']=[body]
  add('solid.extrude',**p)
 if f in ('4032','7089'):
  if f=='4032':polygon('S','0','H')
  else:
   add('sketch.create',plane='YZ',name='Washer');add('sketch.circle.center',center=[0,0],diameter=e('A'));add('sketch.finish');add('solid.extrude',distance=e('H'),body_name=body,name='Washer envelope')
  add('sketch.create',plane='YZ',name='Bore (appearance, approximate)' if f=='4032' else 'Published bore');add('sketch.circle.center',center=[0,0],diameter=e('bore'));add('sketch.finish');add('solid.extrude',distance=e('H'),operation='cut',targets=[body],name='Bore')
 elif f=='4017':
  add('sketch.create',plane='YZ',name='Shank');add('sketch.circle.center',center=[0,0],diameter=e('D'));add('sketch.finish');add('solid.extrude',distance=e('L'),body_name=body,name='Thread envelope');polygon('S','L','H','join','Hex head')
 else:
  sh='L-H' if f=='10642' else 'L'
  pts=[[0,0],[0,e('D/2')],[e(sh),e('D/2')]]
  if f=='10642':pts += [[e('L'),e('A/2')],[e('L'),0]]
  elif f=='4762':pts += [[e('L'),e('A/2')],[e('L+H'),e('A/2')],[e('L+H'),0]]
  else:
   pts += [[e('L'),e('A/2')]]
   for i in range(1,9):
    a=i*math.pi/16;pts.append([e(f'L+H*{math.sin(a):.16g}'),e(f'S/sqrt(3)+(A/2-S/sqrt(3))*{math.cos(a):.16g}')])
   pts += [[e('L+H'),0]]
  add('sketch.create',plane='XY',name='Outline');add('sketch.line',points=pts,closed=True);add('sketch.finish');add('solid.revolve',axis='x',name='Envelope',body_name=body)
  polygon('S','L-T' if f=='10642' else 'L+H-T','T','cut','Socket depth (appearance, approximate)')
 return cmds

def commands(b):
 v=parameters(b);v['L']=b.L
 cmds=[dict(command='component.create',params=dict(name=b.code))]+geometry(b.family,v,b.code)
 if b.family!='7089' and b.d in COARSE_PITCH:
  # Sizes with no ISO 261 coarse pitch (DIN 934 M1.7, M2.3, M2.6, M26 ...) get no cosmetic thread.
  radius=v['bore']/2 if b.family=='4032' else b.d/2
  cmds.append(dict(command='solid.thread',params=dict(face=[b.tl/2,radius,0],designation=designation(b.d),extent='length',length=b.tl,**{'from':[0,radius,0]},name='Cosmetic metric thread')))
 cmds += [dict(command='component.metadata.set',params=dict(component=b.code,part_number=b.code,description=b.description,material=b.suffix or 'Unspecified')),dict(command='document.metadata.set',params=dict(values=dict(part_number=b.code,description=b.description)))]
 return cmds

def parse_build(code):
 b=parse(code);return b,commands(b)
