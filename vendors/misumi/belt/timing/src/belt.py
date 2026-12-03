"""Catalogue timing belts; relaxed circular layout with approximate tooth contours."""
from dataclasses import dataclass
from pathlib import Path
import math
import re
from runtime.table import read_csv
DATA = Path(__file__).resolve().parents[1] / 'data'
PROFILES = {r['profile']: r for r in read_csv(DATA / 'profiles.csv')}
WIDTHS = {(r['profile'], r['nominal']): r for r in read_csv(DATA / 'widths.csv')}
LENGTHS = {(r['profile'], r['number']): r for r in read_csv(DATA / 'lengths.csv')}
APPEARANCE = {r['name']: float(r['value']) for r in read_csv(DATA / 'appearance.csv')}
class CodeError(ValueError):
    pass
@dataclass
class Belt:
    code: str
    profile: str
    number: str
    nominal: str
    teeth: int
    pitch: float
    width: float
    thickness: float
    tooth_height: float
    source: str
    page: str
    @property
    def description(self):
        return f'MISUMI Economy {self.profile} endless timing belt, {self.teeth} teeth, {self.width:g} mm wide; tooth contour and circular layout (appearance, approximate)'
    @property
    def length(self):
        return self.teeth * self.pitch

def parse(code):
    c = code.strip().upper()
    m = re.fullmatch(r'(C-HTBN|C-TTBN|C-TBN)(\d+)(S2M|S3M|S5M|S8M|H3M|H5M|H8M|MXL|XL|L|H|T5|T10)(-?)(\d+)', c)
    if not m:
        raise CodeError('Expected catalogue endless belt code; open-ended belts and additional options are unsupported')
    prefix, number, profile, sep, nominal = m.groups()
    row = PROFILES[profile]
    if prefix != row['prefix'] or sep != ('' if prefix == 'C-TBN' else '-'):
        raise CodeError('Incorrect type prefix or width separator for profile')
    if (profile, number) not in LENGTHS:
        raise CodeError('Belt number not listed in cited catalogue pages')
    if (profile, nominal) not in WIDTHS:
        raise CodeError('Nominal width not listed for profile')
    return Belt(c, profile, number, nominal, int(LENGTHS[profile, number]['teeth']), float(row['pitch']), float(WIDTHS[profile, nominal]['width']), float(row['thickness']), float(row['tooth_height']), row['source'], row['page'])

def commands(b, parametric=False):
    """Two nested loops extrude an annular belt with inward teeth.

    The parametric form uses the same vertices and expressions, with fixed tooth
    topology per belt number. Width and section dimensions remain editable.
    """
    out=[]
    def add(cmd, **kw): out.append({'command':cmd,'params':kw})
    if parametric:
        for name, value in [('pitch',b.pitch),('width',b.width),('thickness',b.thickness),('tooth_height',b.tooth_height)]:
            add('parameters.add', name=name, expression=f'{value:g} mm', unit='mm')
    add('component.create', name=b.code)
    add('sketch.create', plane='XY', name='Belt section')
    radius=b.length/(2*math.pi)
    depth=APPEARANCE['pitch_depth_fraction']*(b.thickness-b.tooth_height)
    outer=radius+depth
    root=outer-(b.thickness-b.tooth_height)
    tip=outer-b.thickness
    frac=APPEARANCE['tooth_fraction']
    def pt(angle, r, expr):
        x,y=math.cos(angle),math.sin(angle)
        return [f'({expr}) * {x:.17g}',f'({expr}) * {y:.17g}'] if parametric else [r*x,r*y]
    re=f'pitch * {b.teeth/(2*math.pi):.17g} + (thickness - tooth_height) * {APPEARANCE["pitch_depth_fraction"]:g}'
    # Outer circle remains exact; inner flanks are an explicitly approximate polygon.
    add('sketch.circle.center', center=[0,0], diameter=f'2 * ({re})' if parametric else 2*outer)
    pts=[]
    for i in range(b.teeth):
        for offset,r,e in [(0,root,f'{re} - thickness + tooth_height'),((1-frac)/2,root,f'{re} - thickness + tooth_height'),((1-frac)/2,tip,f'{re} - thickness'),((1+frac)/2,tip,f'{re} - thickness'),((1+frac)/2,root,f'{re} - thickness + tooth_height')]:
            pts.append(pt(2*math.pi*(i+offset)/b.teeth,r,e))
    add('sketch.line', points=list(reversed(pts)), closed=True)
    add('sketch.finish')
    add('solid.extrude', distance='width' if parametric else b.width, name='Belt (tooth contour: appearance, approximate)', body_name=b.code)
    add('browser.visibility', items=['Belt section'], visible=False)
    add('component.metadata.set', component=b.code, part_number=b.code, description=b.description, material='Chloroprene rubber; glass fiber core')
    add('document.metadata.set', values={'part_number':b.code,'description':b.description})
    return out

def parse_build(code):
    b=parse(code)
    return b,commands(b)
