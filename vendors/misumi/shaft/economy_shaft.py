"""MISUMI Economy stepped and grooved linear shafts, from catalogue tables only.

Shared by the generators under vendors/misumi/shaft/: each folder keeps its own data/ and binds it with `Family`.
X=0 is the left end of the D section; a left step runs from -F to 0 and a right step from L to L+T.
"""
from dataclasses import dataclass, field
from pathlib import Path
import math
import re
from runtime.table import read_csv


class CodeError(ValueError):
    """Unsupported catalogue combination, with an actionable refusal."""


# Values that follow L, in the printed ordering order, per catalogue drawing.
ORDER = {'H': 'FPMT', 'J': 'FPT', 'G': 'FPM', 'C': 'FP', 'A': 'FPMN', 'NA': 'FPN', 'R': ''}
STEPPED_RIGHT = ('H', 'J')


@dataclass
class Shaft:
    code: str
    form: str
    D: float
    L: float
    row: dict
    F: float = 0
    P: float = 0
    T: float = 0
    M: float = 0
    N: float = 0
    segments: list = field(default_factory=list)   # [x, length, diameter]
    grooves: list = field(default_factory=list)    # [x, width, root diameter, label]
    taps: list = field(default_factory=list)       # [x, size, depth, label, depth_is_catalogue]

    @property
    def xmin(self):
        return min(s[0] for s in self.segments)

    @property
    def xmax(self):
        return max(s[0] + s[1] for s in self.segments)

    @property
    def description(self):
        r = self.row
        text = f"MISUMI Economy linear shaft {self.code}; {r['material']}"
        text += f"; hardness: {r['hardness']}; surface: {r['surface']}"
        text += f"; D {r['tolerance']} {fmt3(r['upper'])}/{fmt3(r['lower'])} mm"
        if self.form == 'R':
            text += f"; grooves for {r['ring']}, rings not included"
        else:
            text += '; step diameter P g7'
        return text


def fmt3(value):
    return f'{float(value):+.3f}'


class Family:
    def __init__(self, folder):
        data = Path(folder) / 'data'
        self.types = {r['type']: r for r in read_csv(data / 'types.csv')}
        self.sizes = {r['key']: r for r in read_csv(data / 'sizes.csv')}
        self.tolerances = {r['key']: r for r in read_csv(data / 'tolerances.csv')}
        self.rules = {r['key']: r['value'] for r in read_csv(data / 'rules.csv')}

    def rule(self, key):
        return float(self.rules[key])

    def parse(self, code):
        code = code.strip().upper()
        parts = code.split('-')
        head = re.fullmatch(r'([A-Z]+)(\d+(?:\.\d+)?)', parts[1]) if len(parts) >= 3 and parts[0] == 'E' else None
        if not head:
            raise CodeError('expected E-<type><D>-<L> followed by the catalogue values')
        typ = 'E-' + head.group(1)
        D = float(head.group(2))
        if typ not in self.types:
            raise CodeError("type is not in this family's catalogue table")
        kind = self.types[typ]
        form = kind['form']
        key = f'{D:g}' if form == 'R' else f'{form}:{D:g}'
        if key not in self.sizes:
            raise CodeError(f'D={D:g} is not in the {typ} catalogue table')
        size = self.sizes[key]
        if int(float(size['modelled'])) != 1:
            raise CodeError(f'D={D:g} row of {typ} is not listed on the catalogue page; not modelled')
        tol_key = f"{kind['tolerance']}:{D:g}"
        if tol_key not in self.tolerances:
            raise CodeError(f"D={D:g} is not offered with the {kind['tolerance']} tolerance of {typ}")
        alterations = self.rules['alterations'].split('|')
        rest = parts[2:]
        for token in rest:
            name = re.match(r'[A-Z]*', token).group(0)
            if name in alterations:
                raise CodeError('alteration not modelled: ' + name)
        if not re.fullmatch(r'\d+(?:\.\d+)?', rest[0]):
            raise CodeError('expected a numeric L after E-<type><D>')
        L = float(rest[0])
        order = ORDER[form]
        usage = f'{typ} takes ' + ('no value' if not order else ''.join(f'-{k}<value>' for k in order)) + ' after L'
        if len(rest) - 1 != len(order):
            raise CodeError(usage)
        values = {}
        for letter, token in zip(order, rest[1:]):
            m = re.fullmatch(letter + r'(\d+(?:\.\d+)?)', token)
            if not m:
                raise CodeError(usage)
            values[letter] = float(m.group(1))

        def whole(name, value):
            if value != math.floor(value):
                raise CodeError(name + ' must be given in 1 mm increments')

        def num(column):
            return float(size[column])

        whole('L', L)
        if not num('Lmin') <= L <= num('Lmax'):
            raise CodeError(f"L={L:g} is outside {num('Lmin'):g} to {num('Lmax'):g} for D={D:g}")
        row = dict(kind)
        tol = self.tolerances[tol_key]
        row['upper'], row['lower'] = tol['upper'], tol['lower']
        row['ring'] = size.get('ring', '')
        row['groove_n'] = size.get('groove_n', '')
        s = Shaft(code, form, D, L, row)
        if form == 'R':
            n, w, d = num('groove_n'), num('groove_m'), num('groove_d')
            s.segments = [[0, L, D]]
            s.grooves = [[n - w, w, d, 'Left groove'], [L - n, w, d, 'Right groove']]
            return s
        P = s.P = values['P']
        whole('P', P)
        if not num('Pmin') <= P <= num('Pmax'):
            raise CodeError(f"P={P:g} is outside the D={D:g} selection {num('Pmin'):g} to {num('Pmax'):g}")
        for name in 'FT':
            if name not in values:
                continue
            v = values[name]
            whole(name, v)
            high = self.rule('step_ratio') * P
            if not self.rule('step_min') <= v <= high:
                raise CodeError(f"{name}={v:g} is outside {self.rule('step_min'):g} to 4xP={high:g}")
        F = s.F = values['F']
        T = s.T = values.get('T', 0)
        for name in 'MN':
            if name not in values:
                continue
            v = values[name]
            choices = str(size[name]).split('|')
            if v not in [float(c) for c in choices]:
                raise CodeError(f'{name}{v:g} is not in the D={D:g} thread selection ' + ', '.join(choices))
        M = s.M = values.get('M', 0)
        N = s.N = values.get('N', 0)
        if M and M + self.rule('m_p_clearance') > P:
            raise CodeError(f"M+3={M + self.rule('m_p_clearance'):g} exceeds P={P:g}")
        Y = F + L + T
        if Y > num('Ymax'):
            raise CodeError(f"overall Y={Y:g} exceeds the catalogue maximum {num('Ymax'):g} for D={D:g}")
        if form == 'NA' and N * self.rule('n_l_ratio') > L:
            raise CodeError(f"Nx3={N * self.rule('n_l_ratio'):g} exceeds L={L:g}")
        s.segments = [[-F, F, P], [0, L, D]]
        if form in STEPPED_RIGHT:
            s.segments.append([L, T, P])
        factor = self.rule('tap_factor')
        if M:
            s.taps.append([-F, M, factor * M, 'Left tap', 1])
        if form == 'H':
            s.taps.append([L + T, M, factor * M, 'Right tap', 1])
            if 2 * factor * M >= Y:
                raise CodeError(f'tap depths Mx2 from both ends meet within Y={Y:g}; that depth is not published')
        if form == 'G' and factor * M >= Y:
            raise CodeError(f'tap depth Mx2={factor * M:g} reaches the far end of Y={Y:g}; that depth is not published')
        if N:
            s.taps.append([L, N, factor * N, 'Right tap', 1])
        if form == 'A' and factor * (M + N) >= Y:
            big, small = max(M, N), min(M, N)
            need = self.rule('overlap_big') * big + self.rule('overlap_add') + small
            if Y < need:
                raise CodeError(f'tap depths overlap: Y={Y:g} is below the required {need:g}')
            # The larger thread keeps its effective length; the other is shortened (appearance, approximate).
            other = s.taps[1] if N <= M else s.taps[0]
            other[2] = min(other[2], Y - factor * big - 1)
            other[4] = 0
        return s

    def parse_build(self, code):
        s = self.parse(code)
        return s, commands(s)


def commands(s):
    c = []

    def add(command, **params):
        c.append({'command': command, 'params': params})

    add('component.create', name=s.code)
    for i, (x, n, d) in enumerate(s.segments):
        add('solid.cylinder', diameter=d, height=n, base=[x, 0, 0], axis='X', operation='new' if i == 0 else 'join',
            **({'body_name': s.code} if i == 0 else {'targets': [s.code]}), name=f'Shaft section {i}')
    for x, w, d, label in s.grooves:
        add('sketch.create', plane='XY', name=label + ' sketch')
        add('sketch.line', closed=True, points=[[x, d / 2], [x + w, d / 2], [x + w, s.D], [x, s.D]])
        add('sketch.finish')
        add('solid.revolve', axis='x', operation='cut', targets=[s.code], name=label)
    for x, size, depth, label, published in s.taps:
        add('solid.hole', position=[x, 0, 0], thread=f'M{size:g}', depth=depth, targets=[s.code],
            name=label if published else label + ' (appearance, approximate)')
    add('component.metadata.set', component=s.code, part_number=s.code, description=s.description, material=s.row['material'])
    add('document.metadata.set', values={'part_number': s.code, 'description': s.description})
    return c


def check(s, sc, out, run_measure):
    """Catalogue dimensions measured from the built model, never from vendor CAD."""
    from runtime.check import Rows, cyl_groups, find_key
    from runtime.sc import slug
    replies = run_measure(sc, [{'command': 'inspect.measure', 'params': {}},
                               {'command': 'model.faces', 'params': {'body': s.code}},
                               {'command': 'model.threads', 'params': {}},
                               {'command': 'document.metadata', 'params': {}}], out, slug(s.code))
    R = Rows()
    measured = replies[0]
    body = measured['bodies'][0]
    box = body['bbox']
    src = 'S1 ' + str(s.row['page'])
    faces = replies[1]['faces'] if isinstance(replies[1], dict) else replies[1][0]['faces']
    groups = cyl_groups(faces)

    def plane_at(x):
        for f in faces:
            normal, centre = f.get('plane_normal'), f.get('centroid')
            if normal is not None and centre is not None and abs(abs(normal[0]) - 1) < 1e-6 and abs(centre[0] - x) < .005:
                return True
        return False

    R.eq('one closed body', 1, measured['body_count'] if body['closed'] else 0, src)
    R.num('left end', s.xmin, box['min'][0], .005, src)
    R.num('right end', s.xmax, box['max'][0], .005, src)
    R.num('overall length Y', s.xmax - s.xmin, box['max'][0] - box['min'][0], .005, src)
    R.num('diameter D', s.D, box['max'][1] - box['min'][1], .005, src)
    for i, (x, n, d) in enumerate(s.segments):
        R.true(f'section {i} diameter {d:g}', round(d / 2, 3) in groups, src)
        for end in (x, x + n):
            R.true(f'section {i} end face at {end:g}', plane_at(end), src)
    for x, w, d, label in s.grooves:
        R.true(f'{label} root diameter {d:g}', round(d / 2, 3) in groups, src)
        # N locates the inner groove wall from the adjacent shaft end (S1 04-074).
        datum = x + w if label == 'Left groove' else s.L - x
        R.num(f'{label} axial datum N', float(s.row['groove_n']), datum, .005, src)
        R.true(f'{label} width {w:g}', plane_at(x) and plane_at(x + w), src)
    threads = replies[2]['threads']
    for x, size, depth, label, published in s.taps:
        found = []
        for t in threads:
            if t['designation'] != f'M{size:g}':
                continue
            axis = t['axis'][0]
            found.append(sorted((t['axis_point'][0] + axis * t['start'], t['axis_point'][0] + axis * t['end'])))
        sign = 1 if abs(x - s.xmin) < .005 else -1
        expected = sorted((x, x + sign * depth))
        if published:
            R.true(f'{label} M{size:g} depth {depth:g} at {x:g}',
                   any(abs(a - expected[0]) < .02 and abs(b - expected[1]) < .02 for a, b in found), src)
        else:
            R.true(f'{label} M{size:g} thread at {x:g}',
                   any(abs((a if sign > 0 else b) - x) < .02 for a, b in found), src)
    R.eq('thread count', len(s.taps), len(threads), src)
    R.eq('part number', s.code, find_key(replies[3], 'part_number'), src)
    R.eq('material, tolerance and finish metadata', s.description, find_key(replies[3], 'description'), src)
    if not (s.grooves or s.taps):
        volume = sum(math.pi * d * d * n / 4 for _, n, d in s.segments)
        R.num('nominal volume', volume, body['volume_mm3'], volume * .0005, src)
    return R


def views(part):
    return [('', {'target': [(part.xmin + part.xmax) / 2, 0, 0], 'yaw': -.6, 'pitch': .4,
                  'distance': (part.xmax - part.xmin) * 1.4})]
