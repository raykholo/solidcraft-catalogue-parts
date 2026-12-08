"""THK HSR published tables and model coding (S1); no vendor CAD."""
from dataclasses import dataclass
from pathlib import Path
import re
from runtime.table import read_csv, num
class CodeError(ValueError): pass
class NotModelled(CodeError): pass
DATA = Path(__file__).resolve().parents[1] / 'data'
def load(name, key):
    return {r[key]: {k: num(v) for k,v in r.items()} for r in read_csv(DATA/name)}
BLOCKS=load('blocks.csv','model')
RAILS=load('rails.csv','size')
OPTIONS={(r['model'],r['symbol']): {k:num(v) for k,v in r.items()} for r in read_csv(DATA/'options.csv')}
SYMBOLS=tuple(dict.fromkeys(symbol for model,symbol in OPTIONS))
@dataclass
class Guide:
    code: str
    block: dict
    rail: dict
    n_blocks: int
    rail_length: float
    holes: int
    end_distance: float
    seal: str
    preload: str
    precision: str
    joined: bool
    rails: str
    rail_mount: str
    kind: str = 'set'
    material: str = 'steel'
def parse(code):
    c=re.sub(r'\s+', '', code.upper())
    m=re.fullmatch(r'(HSR\d+X?(?:CA|HA|CB|HB|LC|LR|YR|C|R))(\d+)(QZ)?(SSHH|DDHH|ZZHH|KKHH|UU|SS|DD|ZZ|KK)?(C0|C1)?(M)?\+(\d+)L(UP|SP|H|P)?(T)?(M)?(?:-(I{2,4}))?([KW])?', c)
    if not m: raise CodeError('Expected printed assembly code, e.g. HSR25C2SS C0 +1240L P; standalone block/rail syntax is not printed in the supplied pages')
    model,count,qz,seal,pre,mat,length,prec,joined,railmat,rails,mount=m.groups()
    if model not in BLOCKS: raise CodeError('Unlisted size or block type: '+model)
    if mat or railmat: raise NotModelled('Stainless variants are not modelled')
    seal=(qz or '')+(seal or '')
    if (model,seal) not in OPTIONS: raise NotModelled('Option '+(seal or '(absent)')+' has no printed length for '+model)
    if mount: raise NotModelled('Tapped K/W rail geometry is not yet modelled')
    if joined: raise NotModelled('Jointed rails require manufacturer joint details')
    b=dict(BLOCKS[model]);b['L']=OPTIONS[model,seal]['L'];b['length_source']=OPTIONS[model,seal]['source'];b['length_page']=OPTIONS[model,seal]['page'];r=RAILS[str(b['size'])];n=int(count);length=int(length)
    if not 1<=n<=99: raise CodeError('Block count must be 1 to 99')
    if length>r['maximum']: raise CodeError('Rail exceeds printed maximum length')
    if length<2*r['G']: raise CodeError('Rail shorter than two standard end distances')
    if n*b['L']>length: raise CodeError('Blocks do not fit on rail')
    holes=int((length-2*r['G'])//r['F'])+1
    end=(length-(holes-1)*r['F'])/2
    return Guide(code,b,r,n,length,holes,end,seal,pre or '',prec or '',False,rails or '', 'R')
