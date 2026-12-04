"""Catalogue-driven square racks. The rack is the infinite-radius involute limit."""
from dataclasses import dataclass
from pathlib import Path
import math,re
from runtime.table import read_csv,num
DATA=Path(__file__).resolve().parents[1]/'data'
def rows(name):
 return [{k:num(v) for k,v in r.items()} for r in read_csv(DATA/name)]
TYPES={r['type']:r for r in rows('types.csv')}
SECTIONS={(r['module'],r['stainless']):r for r in rows('section.csv')}
LENGTHS={(r['module'],r['nominal']):r for r in rows('length.csv')}
LIMIT=rows('limits.csv')[0]
END_TAPS={r['module']:[int(x) for x in str(r['allowed']).split('|')] for r in rows('end_taps.csv')}
class CodeError(ValueError): pass
@dataclass
class Rack:
 code:str
 row:dict
 section:dict
 L:float
 machining:str
 holes:list
 end_thread:int=0
 both:bool=False
 @property
 def description(self):
  return f"MISUMI square rack {self.code}; pressure angle {LIMIT['pressure_angle']} degrees; tooth root form (appearance, approximate); nominal dimensions; hardened={self.row['hardened']}"
def parse(code):
 code=code.strip().upper()
 m=re.fullmatch(r'(E-[A-Z]+)(\d+\.\d+)-(.*)',code)
 if not m or m[1] not in TYPES: raise CodeError('Expected a catalogue square-section rack type, module and hole specification')
 t=TYPES[m[1]]; module=float(m[2]); s=SECTIONS.get((module,t['stainless']))
 if not s: raise CodeError('Module is not listed for this type')
 a=m[3].split('-');end=0;both=False
 if re.fullmatch(r'W?MC\d+',a[-1]):
  v=a.pop();both=v.startswith('W');end=int(v.split('MC')[1])
  if end not in END_TAPS[module]: raise CodeError('End thread selection is not listed for this module')
 mode=t['mode']; fixed=mode in ('fixed','position')
 try:
  if fixed: nominal=int(a.pop(0)); lr=LENGTHS[(module,nominal)];L=lr['L']
  machining=a.pop(0)
  if not fixed: L=int(a.pop(0))
 except (ValueError,IndexError,KeyError): raise CodeError('Length or nominal model is not listed') from None
 if machining not in ('N','HT','ST','Z'): raise CodeError('Hole machining must be N, HT, ST or Z')
 if not fixed and not LIMIT['length_min']<=L<=LIMIT['length_max']: raise CodeError('Length must be 20 to 980 mm in 1 mm steps')
 holes=[]
 if mode=='fixed':
  if a: raise CodeError('Fixed hole positions do not accept position options')
  if machining!='N':
   if not lr['K']: raise CodeError('Nominal 100 is available only without holes')
   holes=[(L-lr['B']*(lr['K']-1))/2+i*lr['B'] for i in range(lr['K'])]
 elif mode=='quantity':
  if machining=='N': raise CodeError('Hole quantity type requires HT, ST or Z')
  if len(a)!=2 or not re.fullmatch('K[0-9]+',a[0]) or not re.fullmatch('B[0-9]+',a[1]): raise CodeError('Specify K hole count followed by B pitch')
  k,b=int(a[0][1:]),int(a[1][1:])
  if not LIMIT['K_min']<=k<=LIMIT['K_max'] or not LIMIT['B_min']<=b<=LIMIT['B_max']: raise CodeError('Hole count or pitch outside catalogue range (K 2..12, B 50..500)')
  f=(L-b*(k-1))/2
  if f<LIMIT['end_min']: raise CodeError('End distance F must be at least 15 mm')
  holes=[f+i*b for i in range(k)]
 else:
  if machining=='N':
   if mode=='position' or a: raise CodeError('This hole configuration requires machining and positions')
  else:
   maximum=LIMIT['position_count_fixed' if fixed else 'position_count_free']
   if not 1<=len(a)<=maximum: raise CodeError('Specify one to three fixed-length or one to four free-length positions')
   v=[]
   lo=lr['position_min'] if fixed else LIMIT['position_min_small' if module<=1.5 else 'position_min_large']
   hi=lr['position_max'] if fixed else LIMIT['position_max_small' if module<=1.5 else 'position_max_large']
   for i,x in enumerate(a):
    if not re.fullmatch('ABCD'[i]+r'\d+',x): raise CodeError('Positions must be ordered A, B, C, D in integer millimetres')
    n=int(x[1:])
    if not lo<=n<=hi: raise CodeError('Hole position increment outside catalogue range')
    v.append(n);holes.append(sum(v))
   if sum(v)>L-LIMIT['remainder']: raise CodeError('Sum of hole position increments must not exceed L minus 5 mm')
 return Rack(code,t,s,L,machining,holes,end,both)
def commands(s):
 from .model import geometry,values
 c,_=geometry(values(s),s.code)
 c += [dict(command='component.metadata.set',params=dict(component=s.code,part_number=s.code,description=s.description,material='Stainless steel' if s.row['stainless'] else 'Structural or carbon steel; black oxide')),dict(command='document.metadata.set',params=dict(values=dict(part_number=s.code,description=s.description)))]
 return c
def parse_build(code):
 s=parse(code);return s,commands(s)
