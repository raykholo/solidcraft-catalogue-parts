"""One catalogue package and one model, built only on a SolidCraft worker."""
import sys
from pathlib import Path
from importlib import import_module
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4]))
from runtime.parametric.kit import build_model, write_csv
belt = import_module('vendors.misumi.belt.open-end.src.belt')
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
        prefixes = ['E-LTTBO' if profile in ['T5','T10','XL','L','H'] else 'E-LHTBO','E-LTBOHA','E-LTBONA','E-LTBORA']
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
    add('sketch.create', plane='XY', name='Backing')
    add('sketch.line', points=[[0,'thickness-tooth_height'],['length','thickness-tooth_height'],['length','thickness'],[0,'thickness']], closed=True)
    add('sketch.finish')
    add('solid.extrude', distance='width', name='Backing', body_name=b.code)
    add('sketch.create', plane='XY', name='Tooth (appearance, approximate)')
    add('sketch.line', points=[['pitch/4',0],['3*pitch/4',0],['3*pitch/4','thickness-tooth_height'],['pitch/4','thickness-tooth_height']], closed=True)
    add('sketch.finish')
    add('solid.extrude', distance='width', name='Tooth (appearance, approximate)', operation='join')
    add('solid.pattern.rectangular', features=['Tooth (appearance, approximate)'], dir1=[1,0,0], count1='count', spacing1='pitch', name='Teeth (appearance, approximate)')
    return out

if __name__ == '__main__':
    build()
