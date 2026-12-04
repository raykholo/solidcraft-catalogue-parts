"""Catalogue-table-driven key geometry. All linear values are read from CSV."""
from pathlib import Path
from types import SimpleNamespace
from runtime.table import read_csv
import math
DATA = Path(__file__).resolve().parents[1] / 'data'
TABLE = {r['code']: r for r in read_csv(DATA / 'configurations.csv')}
TORX = 'torx' in str(DATA)
class CodeError(ValueError): pass

def parse(code):
    code = code.strip().upper()
    if code not in TABLE: raise CodeError('No dimensioned catalogue size and series for ' + code)
    row = TABLE[code]
    values = {k: float(row[k]) for k in ['w','a','b','arm','length','radius','bit']}
    if not values['bit']:
        # S1 p.38 / S2 p.60: B and C start at the opposite arm's
        # inside face. Geometry and bbox checks use overall outside extents.
        values['arm'] += values['w']
        values['length'] += values['w']
    return SimpleNamespace(code=code, **values, source=row['source'], page=row['page'])

def commands(s, parametric=False):
    c=[]
    def add(cmd, **p): c.append(dict(command=cmd, params=p))
    val=lambda n: n if parametric else getattr(s,n)
    def expr(e):
        return e if parametric else eval(e, {'__builtins__': {}}, vars(s))
    body='Key' if parametric else s.code
    add('component.create', name=body)
    # Section points are symbolic in the parametric form, numeric in Python.
    points=[]
    for i in range(72 if TORX else 6):
        t=2*math.pi*i/(72 if TORX else 6)
        radial=f'(b + (a-b)*{(1+math.cos(6*t))/2:.16g})/2' if TORX else 'w / 1.7320508075688772'
        points.append([expr(f'({radial})*{math.cos(t):.16g}'),expr(f'({radial})*{math.sin(t):.16g}')])
    # Bit model; key legs share the same section. Curved hex bend uses a quarter revolution.
    def sketch(name, plane, pts):
        add('sketch.create',plane=plane,name=name);add('sketch.line',points=pts,closed=True);add('sketch.finish')
    if s.bit:
        sketch('Section','XY',points)
        add('solid.extrude',distance=val('length'),name='Bit (appearance, approximate)',body_name=body)
    else:
        # Bend lies in YZ. R is the inside bend radius; parsed arms include the opposite width.
        center='radius + w/2'
        shifted=[[p[0], f'({p[1]}) + ({center})' if parametric else p[1]+s.radius+s.w/2] for p in points]
        if s.radius:
            sketch('Bend section','XY',shifted)
            add('solid.revolve',axis='x',angle=90,name='Bend',body_name=body)
            sketch('Long section','XY',shifted)
            add('solid.extrude',distance=expr('radius+w-length'), operation='join',targets=[body],name='Long arm')
            # Parsed arm is the overall extent derived from B and W (S1 p.38 / S2 p.60).
            # XZ extrudes toward +Y; the short arm must extend toward -Y.
            sketch('Short section','XZ',shifted)
            add('solid.extrude',distance=expr('radius+w-arm'),operation='join',targets=[body],name='Short arm')
        else:
            sketch('Long section','XY',points)
            add('solid.extrude',distance=val('length'),name='Long arm',body_name=body)
            sketch('Short section','XZ',points)
            add('solid.extrude',distance=val('arm'),operation='join',targets=[body],name='Sharp bend (appearance, approximate)')
    if not parametric:
        add('component.metadata.set',component=body,part_number=s.code,description='Camcar catalogue key; see not guaranteed list')
        add('document.metadata.set',values={'part_number':s.code})
    return c

def parse_build(code):
    s=parse(code);return s,commands(s)
