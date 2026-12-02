"""Derived resolver tables shared by both package formats; data/ is authoritative."""
from collections import defaultdict
from functools import lru_cache
from . import pulley as p
from . import model

STATE = ('bore', 'mount', 'key_b', 'key_t', 'tap', 'keyed', 'bush_d', 'bush_h', 'bush_z', 'keyless',
         'head_d', 'head_t', 'head_z', 'sleeve_bore', 'collared')


def geometry_key(part):
    return '/'.join((part.family, part.profile, part.width, part.shape, str(part.teeth)))


def state_key(part):
    stem = (part.family, part.profile) if part.family == 'standard' else (part.family, part.profile, part.width, part.shape)
    return '/'.join((*stem, part.spec, f'{part.bore:g}', str(int(part.dims['no_n_taps']))))


def availability_key(part):
    width = part.width
    if part.family == 'standard':
        detail = p.DETAILS[part.profile]
        if not (part.shape == 'A' and part.spec == 'P' and width == detail['p_exception_width']):
            width = '-'
    return '/'.join((part.family, part.profile, width, part.shape, str(part.teeth), part.spec))


def source(row):
    return {k: row[k] for k in ('source', 'page', 'status')}


@lru_cache(maxsize=1)
def tables():
    geometry, bores, types = {}, {}, {}
    available = defaultdict(set)
    exceptional = defaultdict(set)
    available_sources = {}
    def accept(code):
        try:
            part = p.parse(code)
        except ValueError:
            return
        dims = model.values(part)
        key = geometry_key(part)
        citation = dict(source='|'.join(dict.fromkeys(r['source'] for r in part.citations)),
                        page='|'.join(dict.fromkeys(r['page'] for r in part.citations)), status='derived')
        geometry.setdefault(key, dict(key=key, **dims, **citation))
        sk = state_key(part)
        record = dict(key=sk, **{k: dims[k] for k in STATE}, **source(part.citations[-1]))
        if sk in bores and any(bores[sk][k] != record[k] for k in STATE):
            raise ValueError('Bore state varies with tooth count: ' + sk)
        bores[sk] = record
        ak = availability_key(part)
        available[ak].add(f'{part.bore:g}')
        availability_row = (p.BORES[(part.profile, part.shape, part.teeth)] if part.family == 'standard' else
                            p.KEYLESS[(part.family, part.profile, part.width, part.teeth)])
        available_sources[ak] = source(availability_row)
        if part.family == 'standard':
            row = p.BORES[(part.profile, part.shape, part.teeth)]
            if f'{part.bore:g}' not in p.allowed_standard(row, part.profile, part.shape, part.width, part.teeth, part.spec):
                exceptional[ak].add(f'{part.bore:g}')
    for (profile, typ), row in p.TYPES.items():
        types[typ+'/'+profile] = dict(key=typ+'/'+profile, family=row['family'], material=row['material'], surface=row['surface'], **source(row))
    for (profile, shape, n), row in p.BORES.items():
        typ = next(t for (pr, t), r in p.TYPES.items() if pr == profile and r['family'] == 'standard')
        for pr, width in p.WIDTHS:
            if pr != profile:
                continue
            for spec in ('H', 'P', 'N', 'NK'):
                for d in sorted(p.allowed_standard(row, profile, shape, width, n, spec), key=float):
                    accept(f'{typ}{n}{profile}{width}-{shape}-{spec}{d}')
    for (family, profile, width, n), row in p.KEYLESS.items():
        typ = next(t for (pr, t), r in p.TYPES.items() if pr == profile and r['family'] == family)
        for shape in ('E', 'F'):
            for d in sorted(p.choices(row[shape]), key=float):
                accept(f'{typ}{n}{profile}{width}-{shape}-{d}')
    for row in p.table('ordering_examples'):
        accept(row['code'])
    availability = {key: dict(key=key, allowed='|'.join(sorted(vals, key=float)), exceptional='|'.join(sorted(exceptional[key], key=float)),
                              **available_sources[key]) for key, vals in available.items()}
    special = {'codes': dict(key='codes', codes='|'.join(r['code'] for r in p.table('ordering_examples')),
                            source='S649|S651|S653|S655|S657|S659|S661|S663|S665|S667|S669|S671',
                            page='07-010 to 07-032', status='derived')}
    return {name: [rows[key] for key in sorted(rows)] for name, rows in
            dict(geometry=geometry, bores=bores, types=types, availability=availability, special=special).items()}
