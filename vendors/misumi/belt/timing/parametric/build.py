"""Build the timing-belt configuration package; run only on a worker.

Grouped sector cuts preserve the original polygon with at most 500 instances.
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4]))
from vendors.misumi.belt.timing.src import belt
from runtime.parametric.kit import build_model, write_csv
PKG = HERE / 'timing-belt'
NAMES = ['pitch', 'width', 'thickness', 'tooth_height']

def catalogue():
    for (profile, number), length in belt.LENGTHS.items():
        for (wp, nominal), width in belt.WIDTHS.items():
            if wp == profile:
                prefix = belt.PROFILES[profile]['prefix']
                yield belt.parse(f"{prefix}{number}{profile}{'' if prefix == 'C-TBN' else '-'}{nominal}")

def topology(teeth):
    k = (teeth + 499) // 500
    return k, teeth // k, teeth % k


def configuration(k, r):
    return f"Topology {k} {r}"


def command_plan(parts):
    """Cut the polygonal inner opening from a circular blank.

    Solid-level patterns already used by closed-end belts avoid the sketch
    instance cap. Each sector contains k original teeth; the remaining sector
    uses the same vertices, so even the root chords match the Python model.
    The circular pattern's angle is the total sweep (count * angular step).
    """
    seed = parts[0]
    cmds = belt.commands(seed, True)[:4]
    def add(command, **params):
        cmds.append({'command': command, 'params': params})
    # Build every alternative with a non-overlapping partial sweep before
    # suppression; the first activated catalogue row restores both counts.
    add('parameters.add', name='teeth', expression='50', unit='')
    add('parameters.add', name='repeats', expression='2', unit='')
    add('parameters.add', name='outer', expression=(
        'pitch * teeth / 6.283185307179586 + (thickness - tooth_height) * '
        + str(belt.APPEARANCE['pitch_depth_fraction'])), unit='mm')
    add('component.create', name='Timing belt')
    add('sketch.create', plane='XY', name='Backing')
    add('sketch.circle.center', center=[0, 0], diameter='2 * outer')
    add('sketch.finish')
    add('solid.extrude', distance='width', name='Belt', body_name='Timing belt')
    features = []
    frac = belt.APPEARANCE['tooth_fraction']
    def sector(size, start, label):
        sketch, cut = label + ' section', label + ' cut'
        points = [[0, 0]]
        for i in range(size):
            for offset, radius in [(0, 'outer-thickness+tooth_height'),
                    ((1-frac)/2, 'outer-thickness+tooth_height'),
                    ((1-frac)/2, 'outer-thickness'),
                    ((1+frac)/2, 'outer-thickness'),
                    ((1+frac)/2, 'outer-thickness+tooth_height')]:
                angle = f'360 deg * ({start} + {i+offset:.17g}) / teeth'
                points.append([f'({radius}) * cos({angle})', f'({radius}) * sin({angle})'])
        angle = f'360 deg * ({start} + {size}) / teeth'
        points.append([f'(outer-thickness+tooth_height) * cos({angle})',
                       f'(outer-thickness+tooth_height) * sin({angle})'])
        add('sketch.create', plane='XY', name=sketch)
        add('sketch.line', points=points, closed=True)
        add('sketch.finish')
        add('solid.extrude', distance='width', operation='cut', name=cut)
        return sketch, cut
    groups = {}
    for k in sorted({topology(b.teeth)[0] for b in parts}):
        names = list(sector(k, '0', f'Group {k}'))
        pattern = f'Group {k} pattern'
        add('solid.pattern.circular', features=[names[-1]], axis='z', count='repeats',
            angle=f'360 deg * {k} * repeats / teeth', name=pattern)
        names.append(pattern)
        groups[k] = names
        features.extend(names)
        for name in reversed(names):
            add('timeline.suppress', feature=name, suppressed=True)
    leftovers = {}
    for k, r in sorted({(topology(b.teeth)[0], topology(b.teeth)[2]) for b in parts}):
        if not r:
            continue
        names = sector(r, f'repeats * {k}', f'Remainder {k} {r}')
        leftovers[k, r] = names
        features.extend(names)
        for name in reversed(names):
            add('timeline.suppress', feature=name, suppressed=True)
    rows = []
    for k, r in sorted({(topology(b.teeth)[0], topology(b.teeth)[2]) for b in parts}):
        active = set(groups[k]) | set(leftovers.get((k, r), ()))
        values = {'suppress:'+f: f not in active for f in features}
        rows.append((configuration(k, r), values))
    return cmds, features, rows


def build():
    PKG.mkdir(parents=True, exist_ok=True)
    parts = list(catalogue())
    cmds, features, rows = command_plan(parts)
    build_model(PKG, 'timing-belt.sc', cmds, NAMES + ['teeth', 'repeats'],
                features, rows, lambda ids: [], rows[0][0])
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
    # SolidCraft reads [rows] by configuration name, and the nine topology rows carry no catalogue dimension.
    # A code's citation is its profile's (profiles.csv); the resolver returns it with the code.
    # (A capture run with the SolidCraft build stubbed out writes no manifest, so there is nothing to trim.)
    manifest = PKG / 'generator.toml'
    if manifest.exists():
        manifest.write_text(manifest.read_text().split('\n[rows.')[0].rstrip() + '\n')

if __name__ == '__main__':
    build()
