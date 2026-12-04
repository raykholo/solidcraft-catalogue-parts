"""One catalogue package and one model, built only on a SolidCraft worker."""
import sys
from pathlib import Path
from importlib import import_module
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4]))
from runtime.parametric.kit import build_model, write_csv
belt = import_module('vendors.misumi.belt.clamp-plate.src.belt')
PKG = HERE / 'model'
NAMES = ['A', 'B', 'T', 'h', 'L', 'P', 'd', 'pitch']

def write_package():
    rows = list(belt.ROWS.values())
    header = list(rows[0])
    write_csv(PKG/'tables'/'plates.csv', ['key', *header],
              [[r['profile']+r['nominal'], *[r[k] for k in header]] for r in rows])
    return rows

def build():
    write_package()
    parts = [belt.parse(line.split()[0]) for line in (HERE.parent/'codes.txt').read_text().splitlines()
             if line.strip() and not line.startswith(('#','!'))]
    seed = parts[0]
    cmds = belt.commands(seed, True)[:9]
    features = []
    for holes in (4, 6):
        b = next(b for b in parts if b.holes == holes)
        stream = belt.commands(b, True)[9:]
        group = []
        for c in stream:
            if c['command'] == 'component.metadata.set': continue
            if c['command'] in ('sketch.create', 'solid.extrude'):
                c['params']['name'] += f' {holes}'
                if c['command'] == 'solid.extrude' and 'body_name' in c['params']:
                    c['params']['body_name'] = seed.code
                group.append(c['params']['name'])
            cmds.append(c)
        features.extend(group)
        for name in reversed(group):
            cmds.append({'command':'timeline.suppress','params':{'feature':name,'suppressed':True}})
    rows = []
    for b in parts:
        values = {'param:'+n:f'{getattr(b,n):.17g} mm' for n in NAMES}
        values.update({'suppress:'+f: not f.endswith(f' {int(b.holes)}') for f in features})
        rows.append((b.code, values))
    build_model(PKG, 'model.sc', cmds, NAMES, features, rows, lambda ids: [], seed.code)

if __name__ == '__main__':
    build()
