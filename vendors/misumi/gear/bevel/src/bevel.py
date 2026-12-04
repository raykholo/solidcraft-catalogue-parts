"""Bevel catalogue parser and cone envelope. Tooth surfaces are approximate."""
from dataclasses import dataclass
from pathlib import Path
import re,math
from runtime.table import read_csv,num
DATA=Path(__file__).resolve().parents[1]/'data'
SIZES=[{k:num(v) for k,v in r.items()} for r in read_csv(DATA/'sizes.csv')]
TYPES={r['type']:r for r in read_csv(DATA/'types.csv')}
class CodeError(ValueError): pass
@dataclass
class Bevel:
 code:str
 row:dict
 bore:int
 tapped:bool
 @property
 def description(self): return f'MISUMI bevel gear {self.code}; nominal bore PH8; cone and tooth surface (appearance, approximate)'
def parse(code):
 code=code.strip().upper()
 m=re.fullmatch(r'E-(KGEA(?:SH|ST|SK|PT|PK)[BG]?|KG[HTK]S)(\d+\.\d+)-(\d{4})-(\d+)(?:-([LR]))?',code)
 if not m: raise CodeError('Expected catalogue bevel type, module, nominal model and bore')
 typ=m[1];kind='spiral' if typ.startswith(('KGEAPT','KGEAPK')) else 'straight'
 r=next((r for r in SIZES if r['kind']==kind and r['module']==float(m[2]) and str(r['model'])==m[3]),None)
 if r is None: raise CodeError('Module and nominal model combination is not listed')
 if typ=='KGHS' and r['module']==1: raise CodeError('Stainless straight bore is unavailable in module 1.0')
 key='SK' in typ or 'PK' in typ or typ=='KGKS'
 if key: raise CodeError('Keyway dimensions are not printed; keyway variants are not supported')
 if int(m[4]) not in [int(x) for x in str(r['bores']).split('|')]: raise CodeError('Bore is not a listed selection for this gear')
 if kind=='spiral':
  if not m[5]: raise CodeError('Spiral gears require L or R twisting direction')
 elif m[5]: raise CodeError('Straight gears do not accept twisting direction')
 tapped='ST' in typ or 'PT' in typ or typ=='KGTS'
 if tapped and r.get('M_alternative'): raise CodeError('Tap size M4(M5) is ambiguous in this catalogue row; tapped option is unsupported')
 r=dict(r)
 if TYPES['E-'+typ]['material']=='Stainless steel':r['S']=r['S_stainless']
 return Bevel(code,r,int(m[4]),tapped)
def commands(s):
 from .model import geometry,values
 c,_=geometry(values(s),s.code)
 c += [dict(command='component.metadata.set',params=dict(component=s.code,part_number=s.code,description=s.description,material=TYPES[re.match(r'E-[A-Z]+',s.code)[0]]['material']+'; '+TYPES[re.match(r'E-[A-Z]+',s.code)[0]]['surface'])),dict(command='document.metadata.set',params=dict(values=dict(part_number=s.code,description=s.description)))]
 return c
def parse_build(code):
 s=parse(code);return s,commands(s)
