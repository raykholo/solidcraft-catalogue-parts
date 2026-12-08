"""THK SR catalogue tables, S1 A1-220..225; no CAD used."""
import re
from types import SimpleNamespace
from pathlib import Path
from runtime.table import read_csv, num
class CodeError(ValueError): pass
DATA=Path(__file__).resolve().parents[1]/"data"
def numeric(row):
 return {k:(num(v) if k not in ('source','page','status','type','thread','tap') else v) for k,v in row.items()}
BLOCKS={(r['size'],r['type']):numeric(r) for r in read_csv(DATA/'blocks.csv')}
RAILS={r['size']:numeric(r) for r in read_csv(DATA/'rails.csv')}
OPTIONS={(r['size'],r['type'],r['symbol']):r for r in read_csv(DATA/'options.csv')}
PAT=re.compile(r'^SR(?P<size>\d+)(?P<type>TB|SB|W|V|T)(?P<n>\d+)?(?P<seal>QZSSHH|QZDDHH|QZZZHH|QZKKHH|QZUU|QZSS|QZDD|QZZZ|QZKK|SSHH|DDHH|ZZHH|KKHH|UU|SS|DD|ZZ|KK)(?P<pre>C0|C1)?(?P<bm>M)?(?:\+(?P<length>\d+)L(?P<y>Y)?(?P<prec>SP|UP|H|P)?(?P<joint>T)?(?P<rm>M)?(?:-(?P<rails>III|II|IV|I))?(?P<tap>K|W)?)?$')
def parse(code):
 m=PAT.fullmatch(re.sub(r'\s+','',code.upper()))
 if not m: raise CodeError('Expected SR25W2UUC0+1240LYP; no rail-only form is printed')
 g=m.groupdict(); key=(g['size'],g['type'])
 if key not in BLOCKS: raise CodeError('Unlisted SR size/block type')
 option=OPTIONS.get((*key,g['seal']))
 if option is None: raise CodeError('SR size/block type has no published '+g['seal']+' block length in the supplied option tables')
 b=BLOCKS[key].copy(); b['L']=num(option['L']); b['length_source']=option['source']; b['length_page']=option['page']; r=RAILS[g['size']].copy(); n=int(g['n'] or 1); length=float(g['length'] or 0)
 if n<1: raise CodeError('Block count must be positive')
 if not length and n!=1: raise CodeError('A standalone block has count one; supply a rail length for a set')
 if not length and n!=1: raise CodeError('A standalone block has count one; supply a rail length for a set')
 if not length and n!=1: raise CodeError('A standalone block has count one; supply a rail length for a set')
 if not length and n!=1: raise CodeError('A standalone block has count one; supply a rail length for a set')
 if g['bm'] and (not r['stainless_max']): raise CodeError('Stainless block is not listed for this size')
 if g['rm'] and (not r['stainless_max']): raise CodeError('Stainless rail is not listed for this size')
 if length and (length> (r['stainless_max'] if g['rm'] else r['maximum'])): raise CodeError('Rail exceeds published maximum length')
 if g['joint']: raise CodeError('Jointed rail dimensions require THK consultation; not modelled')
 if g['y'] and g['size'] not in ('15','25'): raise CodeError('Y applies only to SR15 and SR25')
 if length and g['size']=='25' and not g['y'] and not g['tap']: raise CodeError('SR25 no-symbol M5 rail hole dimensions are not supplied; use Y')
 if g['size']=='15' and g['y'] and not g['tap']: raise CodeError('SR15 Y M4 rail hole dimensions are not supplied')
 if g['tap']:
  if not r['tap'] or (g['tap']=='W' and g['size'] not in ('15','20')): raise CodeError('Tapped rail type unavailable for this size')
  if g['prec'] in ('SP','UP'): raise CodeError('Tapped rails require precision or lower accuracy')
  r.update(S=r['tap'], hT=r['HR'] if g['tap']=='W' else r['tap_depth'])
 if length and (length<n*b['L']): raise CodeError('Blocks do not fit on rail')
 holes=int((length-2*r['Es'])//r['P'])+1 if length else 0
 if length and holes<1: raise CodeError('Rail too short for mounting holes')
 end=(length-(holes-1)*r['P'])/2 if length else 0
 b.update(H=b['M'],H1=b['H3'],L1=b['L'],M=b['thread'],M_depth=b['depth'],hole='through' if b['hole_d'] else 'thread')
 return SimpleNamespace(code=code,kind='set' if length else 'block',size=g['size'],series='SR'+g['type'],load='',mount='',n_blocks=n,rail_length=length,holes=holes,end_distance=end,rail_mount='T' if g['tap'] else 'R',block=b,rail=r,material='stainless steel' if g['bm'] else 'steel',preload=g['pre'],precision=g['prec'],options=g,notes=[])
BLOCK_GAP=0
