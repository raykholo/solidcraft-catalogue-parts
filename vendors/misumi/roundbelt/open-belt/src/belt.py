"""Catalogue round belt with a circular section; no elasticity simulation."""
from dataclasses import dataclass
from pathlib import Path
import math
import re
from runtime.table import read_csv
DATA = Path(__file__).resolve().parents[1]/'data'
ROWS = {float(r['d']): r for r in read_csv(DATA/'sizes.csv')}
OPTIONS = {r['name']: float(r['value']) for r in read_csv(DATA/'options.csv')}
PREFIX = "E-MBT-N"
CLOSED = False
MESSAGE = "Expected catalogue belt code with listed diameter and whole ordering length within its published range; additional options are unsupported"
class CodeError(ValueError):
    pass
@dataclass
class Belt:
    code: str
    diameter: float
    length: float
    source: str = 'S1'
    page: str = '07-094'
    @property
    def description(self):
        return f'MISUMI Economy polyurethane round belt {self.code}; relaxed layout (appearance, approximate)'
def parse(code):
    c=code.strip().upper()
    m=re.fullmatch(re.escape(PREFIX)+r'(\d+(?:\.\d+)?)-(\d+)',c)
    if not m: raise CodeError(MESSAGE)
    d,l=map(float,m.groups())
    row=ROWS.get(d)
    if not row or not float(row['min_length']) <= l <= float(row['max_length']) or l % OPTIONS['length_step']:
        raise CodeError(MESSAGE)
    return Belt(c,d,l*OPTIONS['length_scale'])
def commands(b,parametric=False):
    out=[]
    def add(cmd,**kw): out.append({'command':cmd,'params':kw})
    if parametric:
        for name,value in [('diameter',b.diameter),('length',b.length)]:
            add('parameters.add',name=name,expression=f'{value:.17g} mm',unit='mm')
    add('component.create',name=b.code)
    add('sketch.create',plane='XY',name='Round section')
    if CLOSED:
        add('sketch.circle.center',center=[0,'length / 6.283185307179586' if parametric else b.length/(2*math.pi)],diameter='diameter' if parametric else b.diameter)
    else:
        add('sketch.circle.center',center=[0,0],diameter='diameter' if parametric else b.diameter)
    add('sketch.finish')
    if CLOSED: add('solid.revolve',axis='x',name='Belt relaxed layout (appearance, approximate)',body_name=b.code)
    else: add('solid.extrude',distance='length' if parametric else b.length,name='Belt straight layout (appearance, approximate)',body_name=b.code)
    add('component.metadata.set',component=b.code,part_number=b.code,description=b.description,material='Polyurethane')
    add('document.metadata.set',values={'part_number':b.code,'description':b.description})
    return out
def parse_build(code):
    b=parse(code)
    return b,commands(b)
