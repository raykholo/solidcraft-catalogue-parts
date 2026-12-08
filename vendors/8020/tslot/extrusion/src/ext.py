"""80/20 profile parser and native command builder."""
import re
from dataclasses import dataclass
from . import profiles as pr
from runtime.table import read_csv
MIN_LENGTH=float(read_csv(pr.DATA/'limits.csv')[0]['value'])

@dataclass
class Extrusion:
    code: str
    profile: str
    length_in: float

    @property
    def description(self):
        return f'80/20 {self.profile} T-slot aluminium extrusion, {self.length_in:g} in. Not made, endorsed or checked by 80/20. Clear anodize colour (appearance, approximate).'


def parse(code):
    m=re.fullmatch(r'(\d{4})-(\d+(?:\.\d+)?)',code)
    if not m: raise ValueError('expected <profile>-<length in inches>; suffixes are not supported by the supplied naming images')
    key,length=m.groups()
    if key not in pr.ROWS: raise ValueError(f'unknown profile {key}; 1040 is not offered')
    length=float(length)
    if not MIN_LENGTH<=length<=float(pr.ROWS[key]['max_length']): raise ValueError('length outside 0.5 to 242 inches')
    return Extrusion(code,key,length)


def sketch(key):
    d=pr.section(key);cmd=[]
    def add(c,**kw): cmd.append({'command':c,'params':kw})
    def mm(p): return [x*pr.INCH for x in p]
    add('sketch.create',plane='YZ',name='Profile'+key)
    for poly in [pr.outline(d)]+pr.voids(d):
        corners=pr.rounded(poly, d)
        for i,(a,m,b,c) in enumerate(corners):
            add('sketch.line',points=[mm(corners[i-1][2]),mm(a)])
            if a != b: add('sketch.arc.three_point',start=mm(a),through=mm(m),end=mm(b))
    for x,y,dia in pr.bores(d): add('sketch.circle.center',center=mm((x,y)),diameter=dia*pr.INCH)
    add('sketch.finish')
    return cmd


def commands(e):
    return [{'command':'component.create','params':{'name':e.code}}]+sketch(e.profile)+[
        {'command':'solid.extrude','params':{'distance':e.length_in*pr.INCH,'name':'Extrusion'+e.profile,'body_name':e.code}},
        {'command':'browser.visibility','params':{'items':['Profile'+e.profile],'visible':False}},
        {'command':'component.metadata.set','params':{'component':e.code,'part_number':e.code,'description':e.description,'material':'6063-T6 aluminium; clear anodize'}},
        {'command':'document.metadata.set','params':{'values':{'part_number':e.code,'description':e.description}}}]


def parse_build(code):
    e=parse(code);return e,commands(e)
