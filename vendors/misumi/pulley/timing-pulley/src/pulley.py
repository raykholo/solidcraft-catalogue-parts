"""Table-driven ordering and geometry for MISUMI Economy timing pulleys.

No CAD reference. CSV ranges describe catalogue availability, not a Cartesian
product. Rack tooth dimensions drive a nominal groove construction; the exact
rolled flank, flange slope and keyless taper are appearance, approximate.
"""
from __future__ import annotations
import math
import re
from functools import lru_cache
from dataclasses import dataclass
from pathlib import Path
from runtime.table import read_csv
from functools import lru_cache

DATA = Path(__file__).resolve().parents[1] / 'data'
APPX = '(appearance, approximate)'


@lru_cache(maxsize=None)
def table(name):
    return read_csv(DATA / (name + '.csv'))


def choices(value):
    """Inclusive integer ranges and explicit fractional/letter selections."""
    result = set()
    for token in value.split('|'):
        if not token or token == '-':
            continue
        if '~' in token:
            lo, hi = map(int, token.split('~'))
            result.update(str(i) for i in range(lo, hi + 1))
        else:
            result.add(token if token.startswith('NK') else f'{float(token):g}')
    return result


def f(row, key, default=0):
    return float(row[key]) if row.get(key) else default


DIAMETERS = {(r['profile'], int(r['teeth'])): r for r in table('diameters')}
WIDTHS = {(r['profile'], r['width_code']): r for r in table('widths')}
DETAILS = {r['profile']: r for r in table('details')}
APPEARANCE = {r['name']: float(r['value']) for r in table('appearance')}
TYPES = {(profile, r['types']): r for r in table('types') for profile in r['profile'].split('|')}
BORES = {(r['profile'], r['shape'], int(n)): r for r in table('bores') for n in r['teeth'].split('|')}
KEYLESS = {(r['family'], r['profile'], w, int(n)): r for r in table('keyless_choices')
           for w in r['widths'].split('|') for n in r['teeth'].split('|')}
BUSHINGS = {(r['profile'], r['d']): r for r in table('keyless_bushings')}
CENTERING = {r['d']: r for r in table('centering')}
CODE = re.compile(r'^(E-[A-Z]+)([0-9]{1,3})(S2M|S3M|S5M|S8M|MXL|XL|L|T10|T5)([0-9]{3})-([ABKEF])-(H|P|NK|N)?([0-9]+(?:\.[0-9]+)?)$')
ERROR = 'Unsupported timing pulley selection; use the catalogue tooth count, belt width, shape and bore options.'


@dataclass
class Pulley:
    code: str
    type: str
    profile: str
    teeth: int
    width: str
    shape: str
    spec: str
    bore: float
    family: str
    material: str
    surface: str
    dims: dict
    citations: list

    @property
    def description(self):
        return (f'MISUMI Economy timing pulley {self.code}; {self.teeth} teeth; '
                f'pitch diameter {self.dims["pd"]:g} mm; outside diameter {self.dims["od"]:g} mm; '
                f'bore {self.bore:g} mm H7; {self.material}; {self.surface}. '
                'Nominal catalogue dimensions. Rolled tooth flank, flange slope, '
                'tap depth and keyless taper (appearance, approximate).')


def allowed_standard(row, profile, shape, width, teeth, spec):
    if spec == 'NK':
        return {'10'} if 'NK10' in choices(row['N']) else set()
    allowed = choices(row[spec]) if spec in ('H', 'P', 'N') else set()
    if spec in ('H', 'P') and allowed:
        numeric = [float(x) for x in allowed]
        lo, hi = min(numeric), max(numeric)
        allowed |= {x for x in choices(DETAILS[profile]['extra_bore']) if lo <= float(x) <= hi}
    if spec == 'N':
        allowed -= choices(DETAILS[profile]['exclude_n'])
        allowed = {x for x in allowed if not x.startswith('NK')}
    detail = DETAILS[profile]
    if spec == 'P' and shape == 'A' and width == detail['p_exception_width'] and teeth <= f(detail, 'p_exception_teeth'):
        return set()
    return allowed


@lru_cache(maxsize=100000)
def parse(code):
    c = code.strip().upper()
    match = CODE.fullmatch(c)
    if not match:
        raise ValueError(ERROR)
    typ, ns, profile, width, shape, spec, ds = match.groups()
    n, d, spec = int(ns), float(ds), spec or ''
    # Numeric spellings are canonical: fractional footnotes are accepted, leading
    # zero and trailing zero variants are not additional catalogue codes.
    if ns != str(n) or ds != f'{d:g}':
        raise ValueError(ERROR)
    t = TYPES.get((profile, typ))
    r, w = DIAMETERS.get((profile, n)), WIDTHS.get((profile, width))
    if not t or not r or not w:
        raise ValueError(ERROR)
    family = t['family']
    cites = [r, w, t, DETAILS[profile]]
    dims = {name.lower(): f(r, name) for name in ('PD', 'OD', 'F', 'E')}
    override = next((x for x in table('diameter_overrides') if x['profile'] == profile and x['shape'] == shape and str(n) in choices(x['teeth'])), None)
    if override:
        dims.update(f=f(override, 'F'), e=f(override, 'E'))
        cites.append(override)
    dims.update(a=f(w, 'A'), w=f(w, 'W'), bore=d, teeth=n,
                flange_t=f(DETAILS[profile], 'flange_t'), shoulder=f(DETAILS[profile], 'shoulder'),
                tap_angle=f(DETAILS[profile], 'tap_angle'))
    dims.update(hub=0., hub_start=dims['w'], hub_d=d, key_b=0., key_t=0., tap=0., bush_d=d,
                bush_h=0., bush_z=0., mount=d, flange_right=float(shape != 'K'),
                head_d=d, head_t=0., head_z=0., sleeve_bore=d, collared=0.)
    detail = DETAILS[profile]
    dims['no_n_taps'] = float(shape == 'A' and (detail['no_n_taps'] == '1' or
                              (profile == 'XL' and width == detail['p_exception_width'] and n <= f(detail, 'p_exception_teeth'))))
    tooth = next(row for row in table('tooth_profiles') if row['profile'] == profile and
                 (not row['max_teeth'] or n <= int(row['max_teeth'])) and
                 (profile != 'MXL' or bool(row['max_teeth']) == (n <= 23)))
    cites.append(tooth)
    dims.update(pitch=f(tooth, 'pitch'), depth=f(tooth, 'groove_depth'),
                groove=f(tooth, 'groove_width'), angle=f(tooth, 'flank_angle', APPEARANCE['fallback_flank_angle']),
                root_r=f(tooth, 'root_radius'), tip_r=f(tooth, 'tip_radius'),
                curved=float(bool(tooth['flank_radius'])),
                flank_r=f(tooth, 'flank_radius', f(tooth, 'pitch')))
    if family == 'standard':
        row = BORES.get((profile, shape, n))
        if not row or ds not in allowed_standard(row, profile, shape, width, n, spec):
            # The explicit fractional T10 ordering example takes precedence over
            # the generic 1 mm increment header, for that exact printed example.
            if c not in {x['code'] for x in table('ordering_examples')}:
                raise ValueError(ERROR)
        restriction = next((x for x in table('width_restrictions') if x['profile'] == profile and str(n) in choices(x['teeth'])), None)
        if restriction and width not in restriction['widths'].split('|'):
            raise ValueError(ERROR)
        cites.append(row)
        if shape in ('B', 'K'):
            large = f(w, 'large_teeth')
            length = f(w, 'L_large' if large and n >= large else 'L_small')
            start = dims['shoulder'] + dims['a'] if shape == 'K' else dims['w']
            dims.update(hub=length - start, hub_start=start, hub_d=f(row, 'D'))
        if shape == 'K':
            # Its D and F share one merged cell, and the published E is unchanged.
            dims['f'] = f(row, 'D')
        if spec in ('N', 'NK'):
            key = next((x for x in table('keyways') if x['spec'] == spec and ds in choices(x['bores'])), None)
            dims.update(key_b=f(key, 'b') if key else d * APPEARANCE['key_width_ratio'],
                        key_t=f(key, 't') if key else d * APPEARANCE['key_depth_ratio'])
            if key:
                cites.append(key)
        no_taps = spec in ('N', 'NK') and bool(dims['no_n_taps'])
        if spec in ('P', 'N', 'NK') and not no_taps:
            tap = next((x for x in table('threads') if x['profile'] == profile and
                        f(x, 'lo') <= d <= f(x, 'hi')), None)
            if tap:
                dims['tap'] = f(tap, 'M'); cites.append(tap)
    else:
        row = KEYLESS.get((family, profile, width, n))
        if spec or shape not in ('E', 'F') or not row or ds not in choices(row[shape]):
            raise ValueError(ERROR)
        cites.append(row)
        detail = next(x for x in table('keyless_details') if x['family'] == family and x['profile'] == profile and width in x['widths'].split('|'))
        cites.append(detail)
        if family == 'HTL':
            bush = BUSHINGS.get((profile, ds))
            short = shape == 'F' and (profile == 'S5M' or width == '150' or
                    (width == '250' and d > 30) or (width == '300' and d > 32))
            if not bush or not bush['D_SH' if short else 'D_ST']:
                raise ValueError(ERROR)
            bd, projection = f(bush, 'D_SH' if short else 'D_ST'), f(bush, 'L')
            # The unprinted insertion depth is a construction choice.
            inserted = dims['w'] / 2
            bz = f(detail, 'F_offset') if short else -projection
            bh = inserted if short else projection + inserted
            dims.update(mount=bd, bush_d=bd, bush_z=bz, bush_h=bh)
        else:
            bush = CENTERING.get(ds)
            if not bush or not bush['D2' if family == 'HHAA' else 'D1']:
                raise ValueError(ERROR)
            if family == 'HHAA':
                bd, projection = f(bush, 'D2'), f(bush, 'B')
                insert = dims['w'] / 2
                dims.update(mount=bd, bush_d=bd, bush_z=-projection if shape == 'E' else dims['w']-insert,
                            bush_h=insert+projection)
                add = f(detail, 'inner_add')
                if ds in choices(detail['inner_small_bores']):
                    add = f(detail, 'inner_add_small')
                elif ds in choices(detail['inner_special_bores']):
                    add = f(detail, 'inner_add_special')
                dims.update(head_d=f(bush, 'G'), head_t=f(bush, 'n'),
                            head_z=dims['bush_z'] if shape == 'E' else dims['bush_z']+dims['bush_h']-f(bush, 'n'),
                            sleeve_bore=d+add, collared=1.)
            else:
                bd, projection = f(bush, 'D1'), f(bush, 'L')
                insert = f(detail, 'Y_large' if d >= f(detail, 'large_bore') else
                           'Y_medium' if d >= f(detail, 'medium_bore') else 'Y_small', dims['w']/2)
                dims.update(mount=bd, bush_d=bd, bush_z=-projection if shape == 'E' else dims['w']-insert,
                            bush_h=projection+insert)
        cites.append(bush)
    dims['length'] = max(dims['w'], dims['hub_start'] + dims['hub'])
    position = next((r for r in table('tap_positions') if r['profile'] == profile and r['shape'] == shape
                     and f(r, 'teeth_lo') <= n <= f(r, 'teeth_hi')), None)
    dims['tap_z'] = (dims['length'] - f(position, 'from_end') if position else
                     dims['hub_start'] + dims['hub']/2 if shape in ('B', 'K') else dims['w']/2)
    if position:
        cites.append(position)
    # Directly printed rack dimensions drive the nominal groove section. For
    # curvilinear S profiles the interpolation is explicitly appearance only.
    dims['bottom_half'] = (dims['groove']/2 if not profile.startswith('S') else
                           dims['pitch'] * APPEARANCE['tooth_half_fraction'])
    dims['mouth_half'] = (dims['groove']/2 if profile.startswith('S') else
                          dims['bottom_half'] + dims['depth'] * math.tan(math.radians(dims['angle'])))
    return Pulley(c, typ, profile, n, width, shape, spec, d, family, t['material'], t['surface'], dims, cites)


def candidates():
    """All structural catalogue rows; bore endpoints and each spec exercise rows."""
    out = set(r['code'] for r in table('ordering_examples'))
    for (profile, shape, n), row in BORES.items():
        typ = next(t for (p, t), r in TYPES.items() if p == profile and r['family'] == 'standard')
        for p, width in WIDTHS:
            if p != profile:
                continue
            for spec in ('H', 'P', 'N', 'NK'):
                ds = allowed_standard(row, profile, shape, width, n, spec)
                numeric = sorted(ds, key=float)
                for d in numeric[:1] + numeric[-1:]:
                    code = f'{typ}{n}{profile}{width}-{shape}-{spec}{d}'
                    try:
                        parse(code); out.add(code)
                    except ValueError:
                        pass
    for (family, profile, width, n), row in KEYLESS.items():
        typ = next(t for (p, t), r in TYPES.items() if p == profile and r['family'] == family)
        for shape in ('E', 'F'):
            for d in choices(row[shape]):
                code = f'{typ}{n}{profile}{width}-{shape}-{d}'
                try:
                    parse(code); out.add(code)
                except ValueError:
                    pass
    # Cover every finish/material row without duplicating the full geometric sweep.
    for (profile, typ), t in TYPES.items():
        for existing in sorted(out):
            seed = parse(existing)
            if seed.profile != profile or seed.family != t['family']:
                continue
            variant = seed.code.replace(seed.type, typ, 1)
            try:
                parse(variant)
            except ValueError:
                continue
            out.add(variant)
            break
    # A deterministic set cover checks every cited row and each tooth-count /
    # shape, with bore-range endpoints, without multiplying all finishes, widths
    # and bore specifications into redundant SolidCraft builds.
    import heapq
    rows = {id(row): (name, i) for name in ('diameters', 'widths', 'details', 'types', 'bores',
            'tooth_profiles', 'keyways', 'threads', 'keyless_choices', 'keyless_details',
            'keyless_bushings', 'centering', 'tap_positions', 'diameter_overrides') for i, row in enumerate(table(name))}
    ordered = sorted(out)
    features = []
    for code in ordered:
        part = parse(code)
        fs = {('row', *rows[id(r)]) for r in part.citations if id(r) in rows}
        fs.add(('type', part.type, part.profile))
        fs.add(('spec', part.profile, part.shape, part.spec))
        fs.add(('shape', part.family, part.profile, part.shape, part.teeth))
        if part.family != 'standard':
            fs.add(('keyless-width', part.family, part.profile, part.width, part.shape))
            fs.add(('bushing', part.family, part.profile, part.bore,
                    part.dims['bush_d']))
        else:
            row = BORES[(part.profile, part.shape, part.teeth)]
            ds = sorted(allowed_standard(row, part.profile, part.shape, part.width, part.teeth, part.spec), key=float)
            if ds and f'{part.bore:g}' == ds[-1]:
                fs.add(('endpoint', id(row), part.spec))
        features.append(fs)
    inverted = {}
    for index, fs in enumerate(features):
        for feature in fs:
            inverted.setdefault(feature, set()).add(index)
    remaining = set(inverted)
    scores = [len(fs) for fs in features]
    heap = [(-score, i) for i, score in enumerate(scores)]
    heapq.heapify(heap)
    selected = set(r['code'] for r in table('ordering_examples'))
    while remaining:
        score, index = heapq.heappop(heap)
        if -score != scores[index]:
            continue
        selected.add(ordered[index])
        for feature in features[index] & remaining:
            remaining.remove(feature)
            for other in inverted[feature]:
                scores[other] -= 1
                heapq.heappush(heap, (-scores[other], other))
    return sorted(selected)


def parse_build(code, **options):
    if options:
        raise ValueError(ERROR)
    part = parse(code)
    from .model import commands
    return part, commands(part)
