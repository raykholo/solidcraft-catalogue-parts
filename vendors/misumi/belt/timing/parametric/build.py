"""Build the timing-belt configuration package; run only on a worker.

One suppressed sketch/extrusion pair per distinct tooth count preserves arbitrary
catalogue tooth counts without imposing the sketch pattern engine's count cap.
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4]))
from vendors.misumi.belt.timing.src import belt
from runtime.parametric.kit import build_model, write_csv
from dataclasses import replace
PKG = HERE / 'timing-belt'
NAMES = ['pitch', 'width', 'thickness', 'tooth_height']

def catalogue():
    for (profile, number), length in belt.LENGTHS.items():
        for (wp, nominal), width in belt.WIDTHS.items():
            if wp == profile:
                prefix = belt.PROFILES[profile]['prefix']
                yield belt.parse(f"{prefix}{number}{profile}{'' if prefix == 'C-TBN' else '-'}{nominal}")

def build():
    PKG.mkdir(parents=True, exist_ok=True)
    parts = list(catalogue())
    seed = parts[0]
    counts = sorted({b.teeth for b in parts})
    cmds = belt.commands(seed, True)[:4]
    cmds.append({'command':'component.create', 'params':{'name':'Timing belt'}})
    features = []
    for teeth in counts:
        b = replace(seed, teeth=teeth)
        # Use safe dimensions while building this topology; configurations restore
        # the catalogue section. Each alternative is suppressed immediately.
        stream = belt.commands(b, True)[5:]
        sketch, solid = f'Section {teeth}', f'Belt {teeth}'
        for c in stream:
            if c['command'] in ('component.metadata.set', 'document.metadata.set', 'browser.visibility'):
                continue
            if c['command'] == 'sketch.create': c['params']['name'] = sketch
            if c['command'] == 'solid.extrude': c['params'].update(name=solid, body_name='Timing belt')
            cmds.append(c)
        features += [sketch, solid]
        for f in (solid, sketch):
            cmds.append({'command':'timeline.suppress','params':{'feature':f,'suppressed':True}})
    rows = []
    for b in parts:
        values = {'param:'+n: f'{getattr(b,n):.17g} mm' for n in NAMES}
        values.update({'suppress:'+f: f not in (f'Section {b.teeth}', f'Belt {b.teeth}') for f in features})
        rows.append((b.code, values))
    build_model(PKG, 'timing-belt.sc', cmds, NAMES, features, rows, lambda ids: [], seed.code)
    write_tables()

def write_tables():
    parts = list(catalogue())
    write_csv(PKG/'tables'/'lengths.csv', ['key','teeth','source','page','status'],
              [[profile+':'+number,r['teeth'],r['source'],r['page'],r['status']] for (profile,number),r in belt.LENGTHS.items()])
    # The package resolves codes from these three cited tables (one row per profile, belt number and width), not a
    # row per code: the code table would exceed the package table size limit.
    write_csv(PKG/'tables'/'profiles.csv', ['key','prefix','pitch','thickness','tooth_height','source','page','status'],
              [[p,r['prefix'],r['pitch'],r['thickness'],r['tooth_height'],r['source'],r['page'],r['status']] for p,r in belt.PROFILES.items()])
    write_csv(PKG/'tables'/'widths.csv', ['key','width','source','page','status'],
              [[profile+':'+nominal,r['width'],r['source'],r['page'],r['status']] for (profile,nominal),r in belt.WIDTHS.items()])
    (PKG/'tables'/'codes.csv').unlink(missing_ok=True)

if __name__ == '__main__':
    build()
