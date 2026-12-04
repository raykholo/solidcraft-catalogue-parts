"""One catalogue package and one model, built only on a SolidCraft worker."""
import sys
from pathlib import Path
from importlib import import_module
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4]))
from runtime.parametric.kit import build_model, write_csv
belt = import_module('vendors.misumi.belt.closed-end.src.belt')
PKG = HERE / 'model'
NAMES = ['pitch', 'width', 'thickness', 'tooth_height', 'length']

def write_package():
    rows = list(belt.ROWS.values())
    header = list(rows[0])
    write_csv(PKG/'tables'/'sections.csv', ['key', *header],
              [[r['profile']+r['nominal'], *[r[k] for k in header]] for r in rows])
    return rows

def build():
    write_package()
    parts = [belt.parse(line.split()[0]) for line in (HERE.parent/'codes.txt').read_text().splitlines()
             if line.strip() and not line.startswith(('#','!'))]
    parts = []
    for (profile, nominal), r in belt.ROWS.items():
        prefixes = ['E-LLTBJ','E-LLTBH','E-LLTBN','E-LLTBR']
        for prefix in prefixes:
            parts.append(belt.parse(f"{prefix}-{profile}{nominal}-{r['min_teeth']}"))
    seed = parts[0]
    cmds = model_commands(seed)
    features = []
    rows = []
    for b in parts:
        values = {'param:'+n: f'{getattr(b,n):.17g} mm' for n in NAMES}
        rows.append((b.code, values))
    build_model(PKG, 'model.sc', cmds, NAMES, features, rows, lambda ids: [], seed.code)

def model_commands(b):
    out = []
    def add(command, **params): out.append({'command':command,'params':params})
    for n in NAMES: add('parameters.add', name=n, expression=f'{getattr(b,n):.17g} mm', unit='mm')
    add('parameters.add', name='count', expression='length / pitch', unit='')
    add('component.create', name=b.code)
    depth = belt.circular_commands.__globals__['APPEARANCE']['pitch_depth_fraction']
    add('parameters.add', name='outer', expression=f'length/6.283185307179586 + (thickness-tooth_height)*{depth}', unit='mm')
    add('sketch.create', plane='XY', name='Outer')
    add('sketch.circle.center', center=[0,0], diameter='2*outer')
    add('sketch.finish')
    add('solid.extrude', distance='width', name='Belt', body_name=b.code)
    points = [[0,0]]
    for offset, radius in [(0,'outer-thickness+tooth_height'),(.25,'outer-thickness+tooth_height'),(.25,'outer-thickness'),(.75,'outer-thickness'),(.75,'outer-thickness+tooth_height'),(1,'outer-thickness+tooth_height')]:
        points.append([f'({radius})*cos(360 deg*{offset}/count)', f'({radius})*sin(360 deg*{offset}/count)'])
    add('sketch.create', plane='XY', name='Inner sector (appearance, approximate)')
    add('sketch.line', points=points, closed=True)
    add('sketch.finish')
    add('solid.extrude', distance='width', operation='cut', name='Inner sector (appearance, approximate)')
    add('solid.pattern.circular', features=['Inner sector (appearance, approximate)'], axis='z', count='count', angle='360 deg', name='Teeth (appearance, approximate)')
    return out

if __name__ == '__main__':
    build()
