"""Catalogue envelopes and SPIROL CLDP ordering-code resolution.

316 selections use select_special(), because p.20 defines no ordering identifier.
All catalogue dimensions and availability rules are read from cited CSV rows.
"""
from dataclasses import dataclass
from pathlib import Path
import re
from runtime.table import read_csv

DATA = Path(__file__).resolve().parents[1] / 'data'
SIZES = {r['key']: r for r in read_csv(DATA / 'sizes.csv')}
LENGTHS = {r['key']: r for r in read_csv(DATA / 'lengths.csv')}
MATERIALS = {r['key']: r for r in read_csv(DATA / 'materials.csv')}
FINISHES = {r['key']: r for r in read_csv(DATA / 'finishes.csv')}
LIMITS = {r['key']: r for r in read_csv(DATA / 'finish_limits.csv')}
DIMENSIONS = ('nominal','od_max','od_min','chamfer_diameter_max','chamfer_length_ref','hole_min','hole_max')
FORMAT_ERROR = 'Expected CLDP <diameter> x <length> <M|H|L><B|C|D|W><K|T|R|P|F> (pp.12-13).'

class CodeError(ValueError):
    """Invalid catalogue code or unavailable combination."""

def g(v): return format(float(v), 'g')
def size_key(duty, units, d): return f'{duty}-{units}-{g(d)}'

def numeric(s):
    return bool(re.fullmatch(r'(?:\d+(?:\.\d*)?|\.\d+)', s))

@dataclass
class Part:
    code: str
    row: dict
    length_row: dict
    material_code: str
    finish: str

    @property
    def factor(self): return 25.4 if self.row['units'] == 'inch' else 1
    @property
    def L(self): return float(self.length_row['length']) * self.factor
    @property
    def material(self): return MATERIALS[self.material_code]['name']
    def value(self, name): return float(self.row[name]) * self.factor
    @property
    def description(self):
        finish = FINISHES[self.finish]['name'] if self.finish else 'Special 316 selection; no ordering identifier printed'
        return (f'SPIROL {self.code}; {self.material}; {finish}. '
                'Pre-installation solid envelope at D maximum; '
                f'recommended hole {g(self.value("hole_min"))} to {g(self.value("hole_max"))} mm. '
                'Coil and bore omitted; swaged blend replaced by straight cones (appearance, approximate).')
    @property
    def outputs(self):
        return {**{n: g(self.value(n)) for n in DIMENSIONS},
                'length':g(self.L), 'source':'S1', 'page':self.row['page'],
                'part_number':self.code, 'description':self.description}

# SolidCraft keeps its own design properties at the top level; the catalogue's cited values go under this library's key.
NAMESPACE = 'io.github.raykholo.catalogue-parts'

def metadata(outputs):
    top = ('part_number', 'description')
    return {**{k: outputs[k] for k in top}, NAMESPACE: {k: v for k, v in outputs.items() if k not in top}}

def selection(key, length, material, finish):
    row = SIZES.get(key)
    if row is None: raise CodeError('Diameter is absent from the selected duty table.')
    lr = LENGTHS.get(key + '-' + g(length))
    if lr is None: raise CodeError('Diameter/length pairing is absent from the shaded catalogue grid.')
    if material not in lr['materials']:
        raise CodeError('Material is unavailable in this shaded catalogue grid cell.')
    if row['duty'] == '316':
        return Part(f'SPIROL316:{g(row["nominal"])}X{g(length)}', row, lr, material, '')
    if finish not in FINISHES: raise CodeError(FORMAT_ERROR)
    if material not in FINISHES[finish]['materials']:
        raise CodeError('Finish is unavailable for the selected material (p.12).')
    if finish == 'T' and float(row['nominal']) >= float(LIMITS[row['units']]['zinc_diameter_exclusive']):
        raise CodeError('Electroplated zinc is unavailable at or above 8 mm or .312 inch (p.13).')
    code = f'CLDP{g(row["nominal"])}X{g(length)}{row["duty"]}{material}{finish}'
    return Part(code, row, lr, material, finish)

def parse(code):
    s = ''.join(c for c in code.upper().strip() if c not in ' \t\r\n')
    special=re.fullmatch(r'SPIROL316:([0-9.]+)X([0-9.]+)',s)
    if special and all(numeric(v) for v in special.groups()):
        return select_special(*special.groups())
    if not s.startswith('CLDP') or len(s) < 9: raise CodeError(FORMAT_ERROR)
    duty, mat, finish = s[-3:]
    if duty not in 'MHL' or mat not in 'BCDW' or finish not in FINISHES: raise CodeError(FORMAT_ERROR)
    pair = s[4:-3].split('X')
    if len(pair) != 2 or not all(numeric(v) for v in pair): raise CodeError(FORMAT_ERROR)
    d,l = pair
    # The published inch diameters (up to .750) and metric diameters (from .8)
    # do not overlap. Resolve by table membership rather than a guessed unit tag.
    candidates = [k for k,r in SIZES.items() if r['duty']==duty and float(r['nominal'])==float(d)]
    if len(candidates) != 1: raise CodeError('Diameter is absent from the selected duty table.')
    return selection(candidates[0], l, mat, finish)

def select_special(diameter, length):
    """Dimensioned p.20 316 family, without inventing a manufacturer part number."""
    return selection(size_key('316','mm',diameter),length,'316','')

def all_parts():
    """Every shaded length/material/finish combination, including special selections."""
    for lr in LENGTHS.values():
        row = SIZES[lr['size_key']]
        if row['duty']=='316':
            yield select_special(row['nominal'],lr['length']); continue
        for mat in lr['materials']:
            for finish in FINISHES:
                try: yield selection(row['key'],lr['length'],mat,finish)
                except CodeError: continue

def model_parameters(b):
    return dict(od=b.value('od_max'),tip=b.value('chamfer_diameter_max'),
                chamfer=b.value('chamfer_length_ref'),length=b.L,
                finish_index=int(FINISHES[b.finish]['index']) if b.finish else -1)

def commands(b, parametric=False):
    def cmd(command, **params): return {'command': command, 'params': params}
    v = model_parameters(b)
    D,B,C,L = v['od'],v['tip'],v['chamfer'],v['length']
    pre=[]
    if parametric:
        for n,value in v.items(): pre.append(cmd('parameters.add',name=n,expression=str(value),unit='' if n=='finish_index' else 'mm'))
        pts=[[0,0],['length',0],['length','tip / 2'],['length - chamfer','od / 2'],['chamfer','od / 2'],[0,'tip / 2']]
    else: pts=[[0,0],[L,0],[L,B/2],[L-C,D/2],[C,D/2],[0,B/2]]
    return pre + [cmd('component.create',name=b.code),cmd('sketch.create',plane='XY',name='Envelope'),
        cmd('sketch.line',points=pts,closed=True),cmd('sketch.finish'),
        cmd('solid.revolve',axis='x',name='Pin envelope (appearance, approximate)',body_name=b.code),
        cmd('component.metadata.set',component=b.code,part_number=b.code,description=b.description,material=b.material),
        cmd('document.metadata.set',values=metadata(b.outputs))]

def parse_build(code):
    b=parse(code)
    return b,commands(b)
