"""Catalogue clamp plate; rectangular tooth flanks are appearance only."""
from dataclasses import dataclass
from pathlib import Path
import re
from runtime.table import read_csv
DATA=Path(__file__).resolve().parents[1]/'data'
ROWS={(r['profile'],r['nominal']):r for r in read_csv(DATA/'plates.csv')}
class CodeError(ValueError): pass
@dataclass
class Plate:
 code: str
 row: dict
 def __getattr__(self,n):
  v=self.row[n]
  return v if n in ['source','page','profile','nominal'] else float(v)
 @property
 def description(self): return 'MISUMI Economy clamp plate; teeth (appearance, approximate)'
def parse(code):
 c=code.strip().upper();m=re.fullmatch(r'C-TBCR-(S3M|S5M|S8M|T5|T10)([0-9]{3})',c)
 if not m: raise CodeError('Expected catalogue clamp code')
 r=ROWS.get(m.groups())
 if not r: raise CodeError('Unsupported profile or width')
 return Plate(c,r)
def commands(b,parametric=False):
 out=[]
 def add(c,**p):out.append({'command':c,'params':p})
 names=['A','B','T','h','L','P','d','pitch']
 if parametric:
  for n in names:add('parameters.add',name=n,expression=f'{getattr(b,n)} mm',unit='mm')
 def v(n):return n if parametric else getattr(b,n)
 add('component.create',name=b.code)
 add('sketch.create',plane='XY',name='Plate outline')
 add('sketch.line',points=[[0,0],[v('A'),0],[v('A'),v('B')],[0,v('B')]],closed=True)
 # Through holes are inner loops, at L and P spacings.
 for i in range(int(b.holes)//2):
  x=(b.A-b.L)/2+i*b.L/(b.holes/2-1)
  xe=f'(A-L)/2 + L * {i/(b.holes/2-1)}'
  for sign in [-1,1]:
   add('sketch.circle.center',center=[xe if parametric else x,f'(B + P * {sign})/2' if parametric else (b.B+sign*b.P)/2],diameter=v('d'))
 add('sketch.finish')
 add('solid.extrude',distance=v('T'),name='Clamp plate',body_name=b.code)
 # Parallel rectangular grooves from the top; exact depth, approximate flanks.
 add('sketch.create',plane='XY',name='Teeth (appearance, approximate)')
 for i in range(int(b.A/b.pitch)):
  x=(i+.25)*b.pitch;end=min((i+.75)*b.pitch,b.A)
  lo=f'pitch * {i+.25}' if parametric else x
  hi=f'pitch * {i+.75}' if parametric else end
  add('sketch.line',points=[[lo,0],[hi,0],[hi,v('B')],[lo,v('B')]],closed=True)
 add('sketch.finish')
 add('solid.extrude',start_offset=v('T'),distance='-h' if parametric else -b.h,operation='cut',name='Tooth grooves (appearance, approximate)')
 add('component.metadata.set',component=b.code,part_number=b.code,description=b.description,material='Aluminum alloy; clear anodized')
 return out
def parse_build(code):
 b=parse(code);return b,commands(b)
