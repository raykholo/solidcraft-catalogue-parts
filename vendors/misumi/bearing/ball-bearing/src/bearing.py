"""Catalogue envelopes; internal bearing construction is deliberately omitted."""
from dataclasses import dataclass
from pathlib import Path
from runtime.table import read_csv

DATA = Path(__file__).resolve().parents[1] / 'data'
ROWS = {r['code']: r for r in read_csv(DATA / 'sizes.csv')}
REFUSAL = 'Unsupported bearing code or option: select an available row in the 2025 catalogue'
UNAVAILABLE = 'Unavailable for sale in the 2025 catalogue'

@dataclass
class Bearing:
    code: str
    d: float
    D: float
    B: float
    D1: float
    C: float
    material: str
    source: str
    page: str

    @property
    def description(self):
        return f'MISUMI Economy bearing {self.code}; nominal catalogue envelope; internals omitted (appearance, approximate)'


def from_row(r):
    return Bearing(r['code'], *[float(r[k] or 0) for k in ('d', 'D', 'B', 'D1', 'C')], r['material'], r['source'], r['page'])


def parse(code):
    r = ROWS.get(code.strip().upper())
    if r is None:
        raise ValueError(REFUSAL)
    if r['available'] != '1':
        raise ValueError(UNAVAILABLE)
    return from_row(r)


def geometry(d, D, B, D1=None, C=None):
    cmds = []
    def add(command, **params):
        cmds.append(dict(command=command, params=params))
    add('solid.cylinder', diameter=D, height=B, base=[0, 0, 0], axis='Z', operation='new', name='Envelope', body_name='Bearing')
    if D1 is not None:
        add('solid.cylinder', diameter=D1, height=C, base=[0, 0, f'{B} - {C}'], axis='Z', operation='join', targets=['Bearing'], name='Flange')
    add('solid.cylinder', diameter=d, height=B, base=[0, 0, 0], axis='Z', operation='cut', targets=['Bearing'], name='Bore')
    return cmds


def parse_build(code):
    s = parse(code)
    cmds = [dict(command='component.create', params=dict(name=s.code))]
    cmds += geometry(s.d, s.D, s.B, s.D1 if s.C else None, s.C if s.C else None)
    cmds += [dict(command='component.metadata.set', params=dict(component=s.code, part_number=s.code, description=s.description, material=s.material)),
             dict(command='document.metadata.set', params=dict(values=dict(part_number=s.code, description=s.description)))]
    return s, cmds
