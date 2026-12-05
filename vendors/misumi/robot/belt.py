"""Table-driven belt actuator envelopes. Only catalogue CSVs supply dimensions.

The solid is an envelope assembly fused into one body. Internal partitions and
undimensioned outlines are explicitly appearance. No vendor CAD is used.
"""
from dataclasses import dataclass
from pathlib import Path
import re
from runtime.table import read_csv, num

APPX = '(appearance, approximate)'
MATERIAL = 'Aluminum alloy; clear anodized'

class CodeError(ValueError):
    pass

@dataclass
class Robot:
    folder: Path
    code: str
    stroke: int
    position: str
    brand: str
    sensor: str
    row: dict
    d: dict
    a: dict
    ordering: dict

    @property
    def description(self):
        return f'MISUMI Economy belt-driven single axis robot {self.code}. Catalogue envelope and mounting holes; motor supplied separately. Internals, outline details and unlabelled hole coordinates (appearance, approximate).'

    def base_points(self):
        d, r = self.d, self.row
        xs = [d['base_first'] + i * d['base_pitch'] for i in range(int(r['columns']))]
        if d.get('base_end', 0): xs.append(r['length'] - d['base_end'])
        ys = [0] if int(self.ordering['base_rows']) == 1 else [-d.get('base_y', 0)/2, d.get('base_y', 0)/2]
        return [(x, y) for x in xs for y in ys] if int(self.ordering['base_rows']) else []

    def top_points(self):
        xs = [float(x) for x in self.ordering['top_x'].split('|')]
        return [(self.d['origin'] + x, sy * self.d.get('top_y', self.a.get('top_y', 0))/2) for x in xs for sy in (-1, 1)]

def load(folder):
    folder = Path(folder)
    def dims(name): return {r['name']: num(r['value']) for r in read_csv(folder / 'data' / name)}
    rows = {int(r['stroke']): {k: num(v) for k, v in r.items()} for r in read_csv(folder/'data/strokes.csv')}
    return rows, dims('dimensions.csv'), dims('appearance.csv'), read_csv(folder/'data/ordering.csv')[0]

def parse(folder, code):
    rows, d, a, o = load(folder)
    m = re.fullmatch(r'(E-[A-Z]+\d+)-L([1-9]\d*)-([1-9]\d*)-([A-Z]+)-([A-Z])(\d+)-([A-Z])', code.strip().upper())
    if not m: raise CodeError('Invalid ordering code: expected TYPE-L<lead>-<stroke>-<position>-<brand><power>-<sensor>')
    typ, lead, stroke, position, brand, power, sensor = m.groups()
    if typ != o['type']: raise CodeError('Unsupported series for this generator')
    if int(lead) != d['lead']: raise CodeError('Unsupported lead for this series')
    if int(stroke) not in rows: raise CodeError('Unsupported stroke: select a cited catalogue stroke')
    if position not in o['positions'].split('|'): raise CodeError('Unsupported motor position: only the dimensioned primary layout is modelled')
    if brand == 'Z': raise CodeError('Custom motor Z requires separately supplied shaft and installation dimensions')
    if brand not in o['brands'].split('|'): raise CodeError('Unsupported motor brand')
    if power != o['power']: raise CodeError('Unsupported motor power for this series')
    if sensor not in o['sensors'].split('|'): raise CodeError('Unsupported sensor position')
    canonical = f'{typ}-L{lead}-{stroke}-{position}-{brand}{power}-{sensor}'
    return Robot(Path(folder), canonical, int(stroke), position, brand, sensor, rows[int(stroke)], d, a, o)


def geometry(s, symbolic=False, maximum=None):
    """One construction for numeric Python and expression-driven native models.

    In the parametric form all possible base-hole stations exist; configuration
    suppression removes unused stations. The initial model uses the longest row.
    """
    cmds, hidden = [], []
    def add(c, **p): cmds.append({'command': c, 'params': p})
    def val(k):
        if symbolic: return k
        return s.row[k] if k in s.row else s.d[k] if k in s.d else s.a[k]
    def ex(text):
        if symbolic: return text
        # Expressions below are authored here, never taken from a part number.
        return eval(text, {'__builtins__': {}}, dict(s.a, **s.d, **s.row))
    body = 'Robot' if symbolic else s.code
    add('component.create', name='Robot' if symbolic else s.code)
    add('solid.box', length=val('length'), width=val('width'), height=val('base_h'), corner=[0, ex('-width/2'), 0], operation='new', body_name=body, name=f'Base outline {APPX}')
    # A rectangular carriage outline retains only the dimensions printed in the
    # table. Its thickness is an appearance split of the labelled total height.
    add('solid.box', length=val('table_l'), width=val('table_w'), height=ex('top_h-base_h'), corner=[ex('origin-table_l/2'), ex('-table_w/2'), val('base_h')], operation='join', targets=[body], name=f'Carriage outline {APPX}')
    # On the narrow counterbored series the printed section is a bottom web.
    if s.d.get('web', 0):
        add('solid.box', length=ex('length-cavity_start-cavity_end'), width=ex('width-2*wall'), height=ex('base_h-roof-web'), corner=[val('cavity_start'), ex('-width/2+wall'), val('web')], operation='cut', targets=[body], name=f'Internal clearance {APPX}')
    # The external motor is excluded. Only the supplied mount's envelope is
    # represented; an unlabelled split into cover and mount remains appearance.
    if s.d.get('extension', 0):
        add('solid.box', length=val('extension'), width=val('motor_w'), height=val('motor_h'), corner=[ex('-extension'), ex('-width/2'), 0], operation='join', targets=[body], name=f'Motor mount outline {APPX}')

    def holes(name, points, z, bottom=False, thread=None, diameter=None, depth=None):
        add('sketch.create', plane={'origin': [0, 0, z], 'x_dir': [1, 0, 0], 'y_dir': [0, -1 if bottom else 1, 0]}, name=name)
        for x, y in points: add('sketch.point', point=[x, f'-({y})' if symbolic and bottom else -y if bottom else y])
        add('sketch.finish')
        kw = dict(sketch=name, targets=[body], name=name+' cut', depth=depth)
        if thread: kw['thread'] = thread
        else: kw['diameter'] = diameter
        add('solid.hole', **kw)
        hidden.append(name)

    if symbolic:
        xs = [float(x) for x in s.ordering['top_x'].split('|')]
        points = [(f'origin+({x})', f'{sy}*top_y/2') for x in xs for sy in (-1, 1)]
    else: points = s.top_points()
    holes('Table mounting', points, val('top_h'), thread=s.ordering['top_thread'], depth=val('top_depth'))

    base_rows = int(s.ordering['base_rows'])
    count = maximum if symbolic else int(s.row['columns'])
    stations = list(range(count)) if base_rows else []
    if base_rows and s.d.get('base_end', 0): stations.append('end')
    features = []
    for i in stations:
        x = ex('length-base_end') if i == 'end' else (f'base_first+{i}*base_pitch' if symbolic else s.d['base_first']+i*s.d['base_pitch'])
        ys = [0] if base_rows == 1 else [ex('-base_y/2'), ex('base_y/2')]
        name = f'Base station {i}'
        pts = [(x,y) for y in ys]
        if s.ordering['base_thread']:
            holes(name, pts, 0, bottom=True, thread=s.ordering['base_thread'], depth=val('base_depth'))
            features.append((i, name+' cut'))
        else:
            # Cylinder cuts make the flat shoulder and printed web section
            # explicit, without assigning an invented nominal thread to 4.5.
            for j, (px, py) in enumerate(pts):
                nm = name+f' bore {j}'
                add('solid.cylinder', diameter=val('base_d'), height=val('web'), base=[px,py,0], axis='Z', operation='cut', targets=[body], name=nm)
                features.append((i,nm))
                nm = name+f' counterbore {j}'
                add('solid.cylinder', diameter=val('cb_d'), height=val('cb_depth'), base=[px,py,0], axis='Z', operation='cut', targets=[body], name=nm)
                features.append((i,nm))
    add('browser.visibility', items=hidden, visible=False)
    return cmds, features


def parse_build(folder, code):
    s = parse(folder, code)
    cmds, _ = geometry(s)
    cmds += [{'command':'component.metadata.set', 'params':dict(component=s.code, part_number=s.code, description=s.description, material=MATERIAL)},
             {'command':'document.metadata.set', 'params':{'values':dict(part_number=s.code, description=s.description)}}]
    return s, cmds
