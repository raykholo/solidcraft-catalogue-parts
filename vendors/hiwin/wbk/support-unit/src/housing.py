"""Catalogue flange support envelope. Frame: shaft Y, flange flats X, shaft centre Z=0."""
from dataclasses import dataclass
from pathlib import Path
import re
from runtime.table import read_csv, num

FAMILY = Path(__file__).resolve().parents[2].name.upper()
ROWS = {r['code']: {k: num(v) for k, v in r.items()} for r in read_csv(Path(__file__).resolve().parents[1] / 'data/units.csv')}

class CodeError(ValueError):
    """Unsupported catalogue ordering code."""

@dataclass
class Unit:
    code: str
    d: dict
    precision: str = ''
    finish: str = ''
    bearing: str = ''

    @property
    def description(self):
        return f"HIWIN {self.code} support unit; bearing configuration {self.code[5:]}; internal bearing and retention details omitted (appearance, approximate)."

def parse(code):
    raw=code.strip().upper().replace(' ','')
    if not re.fullmatch(r'WBK\d{2}(DF|DFD|DFF)',raw):
        raise CodeError(f"{raw}: expected WBK<two-digit bore><DF|DFD|DFF>; unsupported options")
    if raw not in ROWS:
        raise CodeError(f"{raw}: bearing configuration not offered for this catalogue size")
    return Unit(raw,ROWS[raw])

def geometry(d, body, large=None):
    """Same command topology for numeric Python rows and parameter expressions."""
    c = []
    def add(command, **params): c.append(dict(command=command, params=params))
    def e(key, expression):
        if isinstance(d[key], str): return expression
        return eval(expression, {'__builtins__': {}}, d)
    add('component.create', name=body)
    add('solid.cylinder', diameter=d['D'], height=d['L'], base=[0,e('L','-L/2'),0], axis='Y', operation='new', body_name=body, name='Pilot envelope')
    add('solid.cylinder', diameter=d['D1'], height=e('L','L-L1-L2'), base=[0,e('L','-L/2+L1'),0], axis='Y', operation='join', targets=[body], name='Flange envelope')
    add('solid.cylinder', diameter=d['D2'], height=d['L2'], base=[0,e('L','L/2-L2'),0], axis='Y', operation='join', targets=[body], name='Rear boss')
    for sx in (-1,1):
        add('solid.box', length=e('D1','D1/2+1-A/2'), width=e('L','L+2'), height=e('D1','D1+2'), corner=[e('A','A/2') if sx>0 else e('D1','-D1/2-1'),e('L','-L/2-1'),e('D1','-D1/2-1')], operation='cut', targets=[body], name=f'Flange flat {sx}')
    add('solid.cylinder', diameter=d['d1'], height=e('L','L+2'), base=[0,e('L','-L/2-1'),0], axis='Y', operation='cut', targets=[body], name='Nominal bearing bore d1')
    # The printed drawing uses paired holes around the mounting circle.
    holes=read_csv(Path(__file__).resolve().parents[1]/'data/holes.csv')
    import math
    for hole in holes:
        if large is not None and hole['group'] not in ('both', 'large' if large else 'small'): continue
        i=hole['key']; angle=float(hole['angle'])
        x=e('W',f'W*{math.cos(math.radians(angle))/2}')
        z=e('W',f'W*{math.sin(math.radians(angle))/2}')
        add('solid.cylinder', diameter=d['X'], height=e('L','L+2'), base=[x,e('L','-L/2-1'),z], axis='Y', operation='cut', targets=[body], name=f'Mounting hole {i}')
        add('solid.cylinder', diameter=d['Y'], height=e('Z','Z+1'), base=[x,e('L','-L/2+L1-1'),z], axis='Y', operation='cut', targets=[body], name=f'Mounting counterbore {i}')
    return c

def commands(s):
    c = geometry(s.d, s.code, s.d['d1']>=35)
    c += [{'command':'component.metadata.set','params':dict(component=s.code,part_number=s.code,description=s.description,material="Unspecified")},
          {'command':'document.metadata.set','params':{'values':dict(part_number=s.code,description=s.description)}}]
    return c

def parse_build(code):
    s = parse(code)
    return s, commands(s)
