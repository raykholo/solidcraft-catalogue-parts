"""Catalogue flange support envelope. Frame: shaft Y, flange in X/Z, shaft centre Z=0."""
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
    if bearing and (FAMILY != 'FK' or size not in ('20', '25', '30')):
        raise CodeError(f"{raw}: optional B bearing is not offered for this family and size (p.4)")
    if size == '05' and precision not in (None, 'C7'):
        raise CodeError(f"{raw}: size 05 is offered only with C7 precision (p.4)")
    return Unit(raw, ROWS[key], precision or '', finish, bearing)

def geometry(d, body):
    """Same command topology for numeric Python rows and parameter expressions."""
    c = []
    def add(command, **params): c.append(dict(command=command, params=params))
    def e(key, expression):
        if isinstance(d[key], str): return expression.replace("2**0.5","sqrt(2)")
        return eval(expression, {'__builtins__': {}}, d)
    add('component.create', name=body)
    add('solid.cylinder', diameter=d['D'], height=d['L'], base=[0,e('L','-L/2'),0], axis='Y', operation='new', body_name=body, name='Cylindrical pilot')
    add('solid.cylinder', diameter=d['A'], height=d['H'], base=[0,e('L','-L/2+F'),0], axis='Y', operation='join', targets=[body], name='Flange')
    for sx in (-1,1):
        for sz in (-1,1):
            add('sketch.create',plane={'origin':[0,e('L','L/2+1'),0],'x_dir':[1,0,0],'y_dir':[0,0,1]},name=f'Flat profile {sx} {sz}')
            points=[[e('B',f'{sx}*B/(2**0.5)'),0],[e('A',f'{sx}*A'),0],[e('A',f'{sx}*A'),e('A',f'{sz}*A')],[0,e('A',f'{sz}*A')],[0,e('B',f'{sz}*B/(2**0.5)')]]
            add('sketch.line',points=points,closed=True)
            add('sketch.finish')
            add('solid.extrude',distance=e('L','L+2'),operation='cut',targets=[body],name=f'Diagonal flange flat {sx} {sz}')
            add('browser.visibility',items=[f'Flat profile {sx} {sz}'],visible=False)
    add('solid.cylinder', diameter=d['d1'], height=e('L','L+2'), base=[0,e('L','-L/2-1'),0], axis='Y', operation='cut', targets=[body], name='Nominal bearing bore d1')
    for i,(sx,sz) in enumerate(((1,0),(0,1),(-1,0),(0,-1))):
        x=e('PCD',f'{sx}*PCD/2');z=e('PCD',f'{sz}*PCD/2')
        add('solid.cylinder',diameter=d['X'],height=e('H','H+2'),base=[x,e('L','L/2-H-1'),z],axis='Y',operation='cut',targets=[body],name=f'Mounting hole {i}')
        add('solid.cylinder',diameter=d['Y'],height=e('Z','Z+1'),base=[x,e('L','L/2-Z'),z],axis='Y',operation='cut',targets=[body],name=f'Mounting counterbore {i}')
    return c

def commands(s):
    c = geometry(s.d, s.code)
    c += [{'command':'component.metadata.set','params':dict(component=s.code,part_number=s.code,description=s.description,material="Unspecified")},
          {'command':'document.metadata.set','params':{'values':dict(part_number=s.code,description=s.description)}}]
    return c

def parse_build(code):
    s = parse(code)
    return s, commands(s)
