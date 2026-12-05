"""Catalogue support-unit envelope. Frame: shaft Y, base Z=0, width X."""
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
        return f"HIWIN {self.code} support unit; precision {self.precision or 'unspecified'}; finish {'nickel plating' if self.finish else 'blackening'}; internal bearing and retention details omitted (appearance, approximate)."

def parse(code):
    raw = code.strip().upper()
    m = re.fullmatch(FAMILY + r'(\d{2})(B?)(C[357])?(N?)', raw)
    if not m:
        raise CodeError(f"{raw}: expected {FAMILY}<two-digit size>[B][C3|C5|C7][N]; unsupported options")
    size, bearing, precision, finish = m.groups()
    key = FAMILY + size
    if key not in ROWS:
        raise CodeError(f"{raw}: size not offered in the catalogue")
    if bearing and (FAMILY != 'BK' or size not in ('25', '30', '35', '40')):
        raise CodeError(f"{raw}: optional B bearing is not offered for this family and size (p.4)")
    return Unit(raw, ROWS[key], precision or '', finish, bearing)

def geometry(d, body):
    """Same command topology for numeric Python rows and parameter expressions."""
    c = []
    def add(command, **params): c.append(dict(command=command, params=params))
    def e(key, expression):
        if isinstance(d[key], str): return expression
        return eval(expression, {'__builtins__': {}}, d)
    B, H, L = d['B'], d['H'], d['L']
    add('component.create', name=body)
    add('sketch.create', plane={'origin': [0, e('L','L/2'), 0], 'x_dir':[1,0,0], 'y_dir':[0,0,1]}, name='Housing profile')
    # Drawing dimensions H1 and B1 define the shoulders. Unspecified edge chamfers are omitted.
    add('sketch.line', points=[[e('B','-B/2'),0],[e('B','B/2'),0],[e('B','B/2'),e('H','H1')],[e('B1','B1/2'),e('H','H1')],[e('B1','B1/2'),H],[e('B1','-B1/2'),H],[e('B1','-B1/2'),e('H','H1')],[e('B','-B/2'),e('H','H1')]], closed=True)
    add('sketch.finish')
    add('solid.extrude', distance=L, name='Housing envelope', body_name=body)
    add('solid.cylinder', diameter=d['d1'], height=e('L','L+2'), base=[e('b','b-B/2'),e('L','-L/2-1'),d['h']], axis='Y', operation='cut', targets=[body], name='Nominal bearing bore d1')
    for i, sx in enumerate((-1,1)):
        for j, sy in enumerate((-1,1)):
            x = e('P',f'{sx}*P/2'); y=e('L',f'{sy}*L/4')
            add('solid.cylinder', diameter=d['X'], height=e('H','H+2'), base=[x,y,-1], axis='Z', operation='cut', targets=[body], name=f'Mounting hole {i}{j}; longitudinal placement (appearance, approximate)')
            add('solid.cylinder', diameter=d['Y'], height=e('Z','Z+1'), base=[x,y,e('H','H1-Z')], axis='Z', operation='cut', targets=[body], name=f'Mounting counterbore {i}{j}; longitudinal placement (appearance, approximate)')
    for sx in (-1,1):
        for sz in (-1,0):
            add('solid.cylinder', diameter=d['d2'], height=e('L','L+2'), base=[e('P',f'{sx}*P/2'),e('L','-L/2-1'),e('h',f'h+{sz}*E')], axis='Y', operation='cut', targets=[body], name=f'Face mounting hole {sx} {sz}')
    add('browser.visibility', items=['Housing profile'], visible=False)
    return c

def commands(s):
    c = geometry(s.d, s.code)
    c += [{'command':'component.metadata.set','params':dict(component=s.code,part_number=s.code,description=s.description,material="Unspecified")},
          {'command':'document.metadata.set','params':{'values':dict(part_number=s.code,description=s.description)}}]
    return c

def parse_build(code):
    s = parse(code)
    return s, commands(s)
