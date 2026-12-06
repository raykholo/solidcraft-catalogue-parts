"""THK SHS catalogue facts; ordering grammar on A1-98/100/102."""
import re
from dataclasses import dataclass
from pathlib import Path
from runtime.table import read_csv, num
class CodeError(ValueError): pass
class NotModelled(CodeError): pass
DATA=Path(__file__).resolve().parent.parent/'data'
def typed(row):
 return {k:(num(v) if k not in ('key','type','M','S','source','page','status','symbol') else v) for k,v in row.items()}
BLOCKS={r['key']:typed(r) for r in read_csv(DATA/'blocks.csv')}
RAILS={r['size']:typed(r) for r in read_csv(DATA/'rails.csv')}
OPTIONS={r["key"]:typed(r) for r in read_csv(DATA/"options.csv")}
BLOCK_GAP=10.0 # illustration, appearance only
@dataclass
class Shs:
 code:str
 kind:str
 size:str
 series:str
 n_blocks:int
 rail_length:float
 holes:int
 end_distance:float
 block:dict
 rail:dict
 rail_mount:str='R'
 material:str='carbon steel'
 preload:str=''
 precision:str=''
 options:str=''
 load:str=''
 mount:str=''
 notes:tuple=()
PAT=re.compile(r'^SHS(?P<size>\d{2})(?P<type>LC|LV|LR|C|V|R)(?P<n>\d+)?(?P<qz>QZ)?(?P<seal>KKHH|DDHH|ZZHH|SSHH|UU|SS|DD|ZZ|KK)?(?P<pre>C0|C1)?(?P<bm>M)?(?:\+(?P<len>\d+)L(?P<acc>UP|SP|H|P)?(?P<tape>Z)?(?P<joint>T)?(?P<rm>M)?(?:-(?P<parallel>IV|III|II|I))?(?P<tap>K|W)?)?$')
def parse(code):
 c=re.sub(r'\s+','',code.upper()); m=PAT.fullmatch(c)
 if not m: raise CodeError('Invalid SHS model number')
 d=m.groupdict(); key=d['size']+d['type']
 if key not in BLOCKS: raise CodeError('Size and block type absent from the SHS dimensional tables')
 symbol=(d['qz'] or '')+(d['seal'] or '')
 option=OPTIONS.get(key+':'+symbol)
 if option is None: raise NotModelled(f'Option {symbol or "(missing)"} is not printed for SHS{key} in A1-521/543')
 if d['joint']: raise NotModelled('Jointed rail geometry is not dimensioned in the supplied pages')
 if (d['bm'] or d['rm']) and d['size'] not in ('15','20','25'): raise CodeError('Stainless SHS is printed only for sizes 15–25')
 b=dict(BLOCKS[key]); b.update(L=option['L'], L_source=option['source'], L_page=option['page'], symbol=symbol)
 r=dict(RAILS[d['size']]); n=int(d['n'] or 1)
 if n<1: raise CodeError('Block count must be positive')
 if n>4: raise NotModelled('More than 4 blocks per rail is not modelled')
 length=float(d['len'] or 0); holes=0; E=0
 if not length and n!=1: raise CodeError('Without a rail length only a single block is supported')
 if length:
  limit=r['stainless_max'] if d['rm'] else r['max_length']
  if length>limit: raise CodeError(f'Rail length exceeds printed maximum {limit:g} mm')
  if length<2*r['Es']: raise CodeError('Rail too short for recommended end distances')
  holes=int((length-2*r['Es'])//r['P'])+1; E=(length-(holes-1)*r['P'])/2
  if n*b['L']+(n-1)*BLOCK_GAP>length: raise CodeError('Blocks do not fit on the rail with illustration spacing')
 if d['tap'] and d['acc'] in ('SP','UP'): raise CodeError('Tapped rail is available only through precision grade P')
 if d['tap']=='W' and d['size'] not in ('15','20'): raise CodeError('W tapped rail exists only for SHS15/20')
 if d['tap']=='W': r['hT']=r['HR']
 return Shs(code=code,kind='set' if length else 'block',size=d['size'],series='SHS'+d['type'],n_blocks=n,rail_length=length,holes=holes,end_distance=E,block=b,rail=r,rail_mount='T' if d['tap'] else 'R',material='stainless steel' if d['bm'] else 'carbon steel',preload=d['pre'] or '',precision=d['acc'] or '',options=c)
