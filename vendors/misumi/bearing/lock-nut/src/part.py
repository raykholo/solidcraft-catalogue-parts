"""Catalogue ordering parser and native SolidCraft geometry; dimensions live in data/."""
from pathlib import Path
from dataclasses import dataclass
import math
import re
from runtime.table import read_csv, num
from runtime.metric_thread import thread_designation

DATA = Path(__file__).resolve().parents[1] / 'data'
FAMILY = DATA.parent.name
ROWS = {r['code']: {k: num(v) for k, v in r.items()} for r in read_csv(DATA / 'sizes.csv')}
# ANAW supplies the same AN nut; its angle is a shared published datum.
AN_BEVEL = next((r['nut_angle'] for r in ROWS.values() if r.get('kind') == 'ANAW'), None)
APPEARANCE = {r['name']: num(r['value']) for r in read_csv(DATA / 'appearance.csv')}
INVALID = 'Unsupported ordering code or option'
LENGTH_ERROR = 'Length must be in the catalogue range in 0.1 mm increments'

class CodeError(ValueError):
    """Unsupported ordering choice, with a user-facing reason."""

@dataclass
class Part:
    code: str
    row: dict

    @property
    def description(self):
        r = self.row
        text = self.code + '; ' + r['material'] + '; ' + r['surface']
        if FAMILY == 'shaft-screw':
            text += f'; shaft tolerance {r["shaft_tol_lower"]:g}/{r["shaft_tol_upper"]:g} mm; shoulder R <= {r["root_Rmax"]:g} mm'
        if FAMILY == 'outer-ring-spacer':
            text += f'; D tolerance {r["Dtol_lower"]:+g}/{r["Dtol_upper"]:+g}; d tolerance {r["dtol_lower"]:+g}/{r["dtol_upper"]:+g}; L tolerance {r["Ltol_lower"]:+g}/{r["Ltol_upper"]:+g} mm'
        return text + '; nominal geometry; unspecified edge treatment and thread pilot (appearance, approximate)'

    @property
    def L(self):
        return self.row['L']

    @property
    def D(self):
        return self.row['D']

    @property
    def bodies(self):
        kind = self.row.get('kind')
        return [self.code, self.code + ' upper nut (appearance, approximate)'] if kind == 'eccentric' else [self.code, self.code + ' tooth washer'] if kind == 'ANAW' else [self.code]


def parse(code):
    code = code.strip().upper()
    key, length = code, None
    if FAMILY == 'outer-ring-spacer':
        m = re.fullmatch(r'(E-CLB[ST][BMS]?\d+A?)-(\d+(?:\.\d+)?)', code)
        if not m:
            raise CodeError(INVALID)
        key, length = m[1], float(m[2])
        km = re.fullmatch(r'(E-CLB[ST][BMS]?)(\d+)(A?)', key)
        key = km[1] + str(int(km[2])) + km[3]
        code = key + '-' + f'{length:g}'
    if FAMILY == 'shaft-screw':
        m = re.fullmatch(r'C-BMSB(\d+)-(\d+)', code)
        if m: code = key = f'C-BMSB{int(m[1])}-{int(m[2])}'
    if key not in ROWS:
        raise CodeError(INVALID)
    r = dict(ROWS[key])
    if length is not None:
        if not r['Lmin'] <= length <= r['Lmax'] or abs(length / r['Lstep'] - round(length / r['Lstep'])) > 1e-7:
            raise CodeError(LENGTH_ERROR)
        r['L'] = length
    return Part(code, r)


def commands(s):
    r = s.row
    D, d, L = r['D'], r['d'], r['L']
    cmds = []
    def add(c, **kw):
        cmds.append({'command': c, 'params': kw})
    add('component.create', name=s.code)

    def cylinder(name, dia, height, z, operation='new', body=None):
        kw = dict(name=name, diameter=dia, height=height, base=[0, 0, z], axis='Z', operation=operation)
        kw['body_name' if operation == 'new' else 'targets'] = (body or s.code) if operation == 'new' else [body or s.code]
        add('solid.cylinder', **kw)

    def revolved(name, points, body=None, x=0):
        add('sketch.create', name=name + ' profile', plane={'origin': [x, 0, 0], 'x_dir': [1, 0, 0], 'y_dir': [0, 0, 1]})
        add('sketch.line', points=points, closed=True)
        add('sketch.finish')
        add('solid.revolve', axis='Z', name=name, body_name=body or s.code)

    def thread(name, dia, z, height, designation):
        add('solid.thread', face=[dia / 2, 0, z + height / 2], designation=thread_designation(designation),
            extent='length', length=height, **{'from': [dia / 2, 0, z + height]}, name=name)

    def grooves(body, z, h):
        w, t = r['g'], r['t']
        for i in range(4):
            if i < 2:
                corner = [-w / 2, D / 2 - t if i == 0 else -D / 2 - 1, z - 1]
                a, b = w, t + 1
            else:
                corner = [D / 2 - t if i == 2 else -D / 2 - 1, -w / 2, z - 1]
                a, b = t + 1, w
            add('solid.box', length=a, width=b, height=h + 2, corner=corner, operation='cut', targets=[body], name=f'{body} wrench groove {i + 1}')

    if FAMILY == 'shaft-screw':
        td = float(r['thread'].split('x')[0][1:])
        E, F, C = r['E'], r['F'], r['C']
        revolved('Shaft screw', [[0, 0], [D / 2 - C, 0], [D / 2, C], [D / 2, E], [d / 2, E],
                                [d / 2, E + L], [td / 2, E + L], [td / 2, E + L + F], [0, E + L + F]])
        thread('Cosmetic shaft thread', td, E + L + r['ell'], F - r['ell'], r['thread'])
        # Minimum printed t is modelled as a flat socket floor. No drill point is guaranteed.
        pts = [[r['B'] / math.sqrt(3) * math.cos(math.pi / 6 + i * math.pi / 3),
                r['B'] / math.sqrt(3) * math.sin(math.pi / 6 + i * math.pi / 3)] for i in range(6)]
        add('sketch.create', name='Socket profile', plane='XY')
        add('sketch.line', points=pts, closed=True)
        add('sketch.finish')
        add('solid.extrude', distance=r['t'], operation='cut', targets=[s.code], name='Socket')
    elif FAMILY == 'outer-ring-spacer':
        cylinder('Ring', D, L, 0)
        cylinder('Bore', d, L + 2, -1, 'cut')
    else:
        kind = r['kind']
        if kind in ('AN', 'ANAW'):
            ch = (D - r['seat']) / 2 * math.tan(math.radians(AN_BEVEL))
            revolved('AN nut', [[d / 2, 0], [D / 2, 0], [D / 2, L - ch], [r['seat'] / 2, L], [d / 2, L]])
            thread('Nut cosmetic thread', d, 0, L, r['thread'])
            grooves(s.code, 0, L)
            if kind == 'ANAW':
                body, t = s.bodies[1], r['washer_t']
                z = -t
                cylinder('Washer ring', r['D4'], t, z, body=body)
                cylinder('Washer bore', r['washer_d1'], t + 2, z - 1, 'cut', body)
                # Internal tongue: k is measured from the opposite bore edge to the tongue.
                add('solid.box', length=r['S1'], width=(r['D4'] - r['washer_d1']) / 2 + r['washer_d1'] - r['washer_k'], height=t,
                    corner=[-r['S1'] / 2, r['washer_k'] - r['washer_d1'] / 2, z], operation='join', targets=[body], name='Washer internal tongue')
                # Tangential tab widths are S2; the catalogue leaves the root outline unspecified.
                # Tabs are bent by the published 25 degrees to overall height V.
                for i in range(r['teeth']):
                    a = 2 * math.pi * i / r['teeth']
                    u, v = [math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0]
                    tip = math.sqrt((r['D3'] / 2)**2 - (r['S2'] / 2)**2)
                    hinge = tip - (r['V'] - t) / math.tan(math.radians(r['tab_angle']))
                    root = r['D4'] / 2 - APPEARANCE['edge_break']
                    add('sketch.create', name=f'Tooth {i + 1} profile', plane={'origin': [v[0]*r['S2']/2, v[1]*r['S2']/2, z], 'x_dir': u, 'y_dir': [0, 0, 1]})
                    add('sketch.line', points=[[root, 0], [hinge, 0], [tip, r['V'] - t], [tip, r['V']], [hinge, t], [root, t]], closed=True)
                    add('sketch.finish')
                    add('solid.extrude', distance=r['S2'], operation='join', targets=[body], name=f'Washer tooth {i + 1}')
        elif kind == 'F':
            cylinder('F body', D, L - r['relief'], r['relief'])
            cylinder('Rear seating land', r['seat'], r['relief'], 0, 'join')
            cylinder('Bore', d, L + 2, -1, 'cut')
            thread('Nut cosmetic thread', d, 0, L, r['thread'])
            grooves(s.code, 0, L)
            for i in range(4):
                a = math.radians(r['azimuth'] + i * 90)
                radial = D / 2
                # Enter the outer wall midway along h, away from both end faces.
                # Entry and blind depth are appearance; four axes/angles are printed.
                direction = [-math.sin(math.radians(r['angle']))*math.cos(a), -math.sin(math.radians(r['angle']))*math.sin(a), -math.cos(math.radians(r['angle']))]
                add('solid.hole', name=f'Locking screw {i + 1} (appearance, approximate)', position=[radial*math.cos(a), radial*math.sin(a), L / 2],
                    direction=direction, thread=thread_designation(r['lock_m']), depth=L*APPEARANCE['locking_hole_depth_fraction'], targets=[s.code])
        else:
            B, e, e1 = r['B'], r['e'], r['e1']
            revolved('Lower eccentric nut', [[d/2, 0], [D/2, 0], [D/2, B-e], [r['seat']/2, B], [d/2, B]])
            thread('Lower cosmetic thread', d, 0, B, r['thread'])
            grooves(s.code, 0, B)
            upper, z = s.bodies[1], B - e1
            # Nominal drawing position; offset a and the contact contour are not specified.
            revolved('Upper eccentric nut (appearance, approximate)', [[D/2, z], [D/2, z+B], [d/2, z+B], [d/2, z+e1], [r['seat']/2, z+e1]], body=upper)
            thread('Upper cosmetic thread', d, z+e1, B-e1, r['thread'])
            grooves(upper, z, B)
    add('component.metadata.set', component=s.code, part_number=s.code, description=s.description, material=r['material'] + '; ' + r['surface'])
    add('document.metadata.set', values={'part_number': s.code, 'description': s.description})
    return cmds


def parse_build(code):
    s = parse(code)
    return s, commands(s)
