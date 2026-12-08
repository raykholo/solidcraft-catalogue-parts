"""Construction adapted from vendors/hiwin/hg/guideway/src/build.py.
Envelope outlines and rail channel are appearance, approximate.
"""
from . import catalogue as hg
BLOCK_GAP=hg.BLOCK_GAP
def parse_build(code, appearance=True):
 s=hg.parse(code)
 s.description=description(s)
 return s,commands(s,appearance)
def description(s):
 return "THK SR catalogue envelope; channel and outline (appearance, approximate). Not made or endorsed by THK."
def block_centres(s: object) -> list[float]:
    L = s.block['L']
    if s.kind == 'block':
        return [0.0]
    mid = s.rail_length / 2
    if s.n_blocks == 1:
        return [mid]
    span = (s.n_blocks - 1) * (L + BLOCK_GAP)
    return [mid - span / 2 + i * (L + BLOCK_GAP) for i in range(s.n_blocks)]

def commands(s: object, appearance: bool=True) -> list[dict]:
    """The SolidCraft command list. appearance=False builds the dimensioned bodies only (rail, blocks, holes): no chamfers, grooves,
    end caps and seals, nipple, rail screws, materials or looks. The parametric form of this generator is compared with that."""
    r = s.rail
    ss = s.material == 'stainless steel'
    steel = 'Stainless Steel' if ss else 'Steel'
    cmds: list[dict] = []

    def add(c, **p):
        cmds.append({'command': c, 'params': p})
    add('component.create', name=s.code)
    hidden = []
    if s.kind in ('set', 'rail'):
        add('solid.box', length=s.rail_length, width=r['WR'], height=r['HR'], corner=[0, -r['WR'] / 2, 0], operation='new', body_name='Rail', name='Rail')
        if s.rail_mount == 'R':
            add('sketch.create', plane={'origin': [0, 0, r['HR']], 'x_dir': [1, 0, 0], 'y_dir': [0, 1, 0]}, name='Rail hole')
            add('sketch.point', point=[s.end_distance, 0])
            add('sketch.finish')
            add('solid.hole', sketch='Rail hole', diameter=r['d'], type='counterbore', cb_diameter=r['D'], cb_depth=r['h'], name='Rail hole 1')
        else:
            add('sketch.create', plane={'origin': [0, 0, 0], 'x_dir': [1, 0, 0], 'y_dir': [0, 1, 0]}, name='Rail hole')
            add('sketch.point', point=[s.end_distance, 0])
            add('sketch.finish')
            add('solid.hole', sketch='Rail hole', thread=r['S'], depth=r['hT'], targets=['Rail'], name='Rail hole 1')
        hidden.append('Rail hole')
        if s.holes > 1:
            add('solid.pattern.rectangular', features=['Rail hole 1'], dir1=[1, 0, 0], count1=s.holes, spacing1=r['P'], name='Rail holes')
    if s.kind in ('set', 'block'):
        b = s.block
        for i, cx in enumerate(block_centres(s)):
            nm = f'Block {i + 1}'
            x0 = cx - b['L1'] / 2
            add('solid.box', length=b['L1'], width=b['W'], height=b['H'] - b['H1'], corner=[x0, -b['W'] / 2, b['H1']], operation='new', body_name=nm, name=nm)
            add('solid.box', length=b['L1'] + 2, width=r['WR'], height=r['HR'] - b['H1'], corner=[x0 - 1, -r['WR'] / 2, b['H1']], operation='cut', targets=[nm], name=f'{nm} channel (appearance, approximate)')
            add('sketch.create', plane={'origin': [0, 0, b['H']], 'x_dir': [1, 0, 0], 'y_dir': [0, 1, 0]}, name=f'{nm} holes')
            for dx in ((-b['C']/2,b['C']/2) if b['C'] else (0,)):
                for dy in (-b['B'] / 2, b['B'] / 2):
                    add('sketch.point', point=[cx + dx, dy])
            add('sketch.finish')
            if b['hole'] == 'thread':
                add('solid.hole', sketch=f'{nm} holes', thread=b['M'], depth=b['M_depth'], targets=[nm], name=f'{nm} mounting threads')
            else:
                add('solid.hole', sketch=f'{nm} holes', diameter=b['hole_d'], targets=[nm], name=f'{nm} mounting holes')
            hidden.append(f'{nm} holes')
    add('browser.visibility', items=hidden, visible=False)
    add('component.metadata.set', component=s.code, part_number=s.code, description=description(s), material=s.material)
    add('document.metadata.set', values={'part_number': s.code, 'description': description(s)})
    return cmds
