"""Catalogue-only inch hardened ground machine dowel pins."""
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
import re
import math
from runtime.table import read_csv
DATA=Path(__file__).resolve().parent.parent/'data'
D={r['size']:r for r in read_csv(DATA/'diameters.csv')}
L=read_csv(DATA/'lengths.csv')
RULES={r['name']:float(r['value']) for r in read_csv(DATA/'rules.csv')}
def inch(s):
    s=s.strip().replace('"','')
    if '-' in s:
        a,b=s.split('-',1);return float(Fraction(a)+Fraction(b))
    return float(Fraction(s))
class CodeError(ValueError): pass
@dataclass
class Pin:
    code:str
    size:str
    series:str
    length:float
    row:dict
    @property
    def diameter(self): return float(self.row[self.series])*25.4
    @property
    def description(self): return f'Pin, Hardened Ground Machine Dowel - {self.series.title()} Series, {self.size} x {self.length:g} inch, Steel'
def parse(code):
    c=code.strip()
    m=re.fullmatch(r'DP:(standard|oversize):([^:]+):([^:]+)',c,re.I)
    if not m:
        m=re.fullmatch(r'Pin, Hardened Ground Machine Dowel [–-] (Standard|Oversize) Series, ([\d./-]+)"? x ([\d./-]+)"?, Steel(?:, (Phosphate-Coated))?',c,re.I)
    if not m: raise CodeError('Expected DP:standard:1/4:1 or the catalogue pin designation')
    series,size,length=m.groups()[:3];series=series.lower()
    try:
        size=next((k for k in D if inch(k)==inch(size)),size)
        n=inch(length)
    except (ValueError,ZeroDivisionError): raise CodeError('Diameter and length must be positive inch fractions or decimals') from None
    if size in ('3/32','5/32'): raise CodeError('Table I-26 dimensions 3/32 but preferred lengths print 5/32; conflicting rows excluded')
    if size not in D: raise CodeError('No pin dimensions in Table I-26 for this size')
    if not any(r['size']==size and inch(r['length'])==n for r in L):
        raise CodeError('No preferred length for this size on page 36; the 3/32 versus 5/32 conflict is not corrected by inference')
    return Pin(c,size,series,n,D[size])
def dimensions(p):
    r=p.diameter/2; length=p.length*25.4
    point=float(p.row['point_max'])*25.4/2
    crown=float(p.row['crown_min'])*25.4
    # Select the largest permitted taper angle; this preserves the effective length.
    taper=(r-point)/math.tan(math.radians(RULES['taper_angle_max']))
    if taper+crown>length*(1-RULES['effective_fraction']):
        # Page 36 note 2d expressly permits increasing the angle on short pins.
        taper=length*(1-RULES['effective_fraction'])-crown
    return dict(radius=r,length=length,point=point,crown=crown,taper=taper)
def geometry(v, body):
    r,l,b,c,t=[v[k] for k in ('radius','length','point','crown','taper')]
    q=c/math.sqrt(2)
    return [
        {'command':'sketch.create','params':{'plane':'XY','name':'Pin profile'}},
        {'command':'sketch.line','params':{'points':[[0,0],[l,0],[l,r-c]],'closed':False}},
        {'command':'sketch.arc.three_point','params':{'start':[l,r-c],'through':[l-c+q,r-c+q],'end':[l-c,r]}},
        {'command':'sketch.line','params':{'points':[[l-c,r],[t,r],[0,b],[0,0]],'closed':False}},
        {'command':'sketch.finish','params':{}},
        {'command':'solid.revolve','params':{'axis':'x','name':'Ground pin','body_name':body}},
        {'command':'browser.visibility','params':{'items':['Pin profile'],'visible':False}}]
def commands(p):
    return [{'command':'component.create','params':{'name':p.code}}]+geometry(dimensions(p),p.code)+[
        {'command':'component.metadata.set','params':{'component':p.code,'part_number':p.code,'description':p.description,'material':'Steel'}},
        {'command':'document.metadata.set','params':{'values':{'part_number':p.code,'description':p.description}}}]
def parse_build(code):
    p=parse(code);return p,commands(p)
