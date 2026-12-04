"""Published belt sections; rectangular tooth flanks are appearance only."""
from dataclasses import dataclass
from pathlib import Path
import re
from runtime.table import read_csv
from vendors.misumi.belt.timing.src.belt import commands as circular_commands
DATA=Path(__file__).resolve().parents[1]/'data'
ROWS={(r['profile'],r['nominal']):r for r in read_csv(DATA/'sections.csv')}
class CodeError(ValueError): pass
@dataclass
class Belt:
 code: str
 profile: str
 nominal: str
 teeth: int
 pitch: float
 thickness: float
 tooth_height: float
 width: float
 source: str
 page: str
 @property
 def length(self): return self.teeth*self.pitch
 @property
 def description(self): return f'MISUMI Economy {self.profile} belt; {self.length:g} mm length; tooth contour (appearance, approximate)'
def parse(code):
 c=code.strip().upper()
 m=re.fullmatch(r'(E-[A-Z]+)-(T10|T5|XL|L|H|H3M|H5M|H8M|S3M|S5M|S8M)([0-9]{3})-([0-9]+)',c)
 if not m: raise CodeError('Expected catalogue code')
 prefix,profile,nominal,n=m.groups()
 r=ROWS.get((profile,nominal))
 if r is None: raise CodeError('Unsupported profile or nominal width')
 open_end=DATA.parent.name=='open-end'
 allowed=(['E-LTTBO' if profile in ['T5','T10','XL','L','H'] else 'E-LHTBO','E-LTBOHA','E-LTBONA','E-LTBORA'] if open_end else ['E-LLTBJ','E-LLTBH','E-LLTBN','E-LLTBR'])
 if prefix not in allowed: raise CodeError('Unsupported type for profile')
 if not int(r['min_teeth'])<=int(n)<=int(r['max_teeth']): raise CodeError('Tooth count outside published range')
 return Belt(c,profile,nominal,int(n),*[float(r[k]) for k in ['pitch','thickness','tooth_height','width']],r['source'],r['page'])
def commands(b,parametric=False):
 if DATA.parent.name=='closed-end':
  out=circular_commands(b,parametric)
  for c in out:
   if c['command']=='component.metadata.set': c['params']['material']='Urethane; steel wire; optional nylon fabric'
  return out
 out=[]
 def add(c,**p): out.append({'command':c,'params':p})
 if parametric:
  for n in ['pitch','width','thickness','tooth_height']: add('parameters.add',name=n,expression=f'{getattr(b,n)} mm',unit='mm')
 def v(x): return f'pitch * {x}' if parametric else b.pitch*x
 root='thickness - tooth_height' if parametric else b.thickness-b.tooth_height
 top='thickness' if parametric else b.thickness
 pts=[[0,top],[v(b.teeth),top],[v(b.teeth),root]]
 for i in reversed(range(b.teeth)):
  pts.extend([[v(i+.75),root],[v(i+.75),0],[v(i+.25),0],[v(i+.25),root]])
 pts.append([0,root])
 add('component.create',name=b.code)
 add('sketch.create',plane='XY',name='Belt section')
 add('sketch.line',points=pts,closed=True)
 add('sketch.finish')
 add('solid.extrude',distance='width' if parametric else b.width,name='Belt (appearance, approximate)',body_name=b.code)
 add('component.metadata.set',component=b.code,part_number=b.code,description=b.description,material='Urethane; steel wire; optional nylon fabric')
 return out
def parse_build(code, length=None):
 b=parse(code)
 if length is not None:
  try: count=float(length)/b.pitch
  except (TypeError,ValueError): raise CodeError('Length must be a number in mm')
  if not __import__('math').isfinite(count) or abs(count-round(count))>1e-8: raise CodeError('Length must be an integer multiple of catalogue pitch')
  b=parse(b.code.rsplit('-',1)[0]+'-'+str(round(count)))
 return b,commands(b)
