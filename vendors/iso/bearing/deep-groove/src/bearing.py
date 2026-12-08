"""Catalogue envelopes; internal bearing construction is deliberately omitted."""
from dataclasses import dataclass
from pathlib import Path
from runtime.table import read_csv

DATA = Path(__file__).resolve().parents[1] / 'data'
ROWS = {r['code']: r for r in read_csv(DATA / 'sizes.csv')}
REFUSAL = 'Unlisted bearing size, unavailable closure or unsupported metadata suffix'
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
    r_min: float = 0

    @property
    def description(self):
        return f'ISO deep groove bearing {self.code}; nominal catalogue envelope; internals omitted (appearance, approximate)'


def from_row(r):
    return Bearing(r['code'], *[float(r[k] or 0) for k in ('d', 'D', 'B', 'D1', 'C')], r['material'], r['source'], r['page'], float(r['r_min'] or 0))


def parse(code):
    c = ''.join(code.upper().split())
    # The designation table records page-specific closure availability, including
    # DU/DDU only for rows with a printed speed; dimensions remain in sizes.csv.
    designations = {r['code']: r for r in read_csv(DATA.parent / 'grammar/designations.csv')}
    if c not in designations:
        raise ValueError(REFUSAL)
    s = from_row(ROWS[designations[c]['dimension_code']])
    s.code = c
    return s


# Envelope construction copied from misumi.bearing.ball-bearing; no vendor CAD.
def geometry(d, D, B, D1=None, C=None, r_min=0):
    cmds = []
    def add(command, **params):
        cmds.append(dict(command=command, params=params))
    add('solid.cylinder', diameter=D, height=B, base=[0, 0, 0], axis='Z', operation='new', name='Envelope', body_name='Bearing')
    if D1 is not None:
        add('solid.cylinder', diameter=D1, height=C, base=[0, 0, f'{B} - {C}'], axis='Z', operation='join', targets=['Bearing'], name='Flange')
    add('solid.cylinder', diameter=d, height=B, base=[0, 0, 0], axis='Z', operation='cut', targets=['Bearing'], name='Bore')
    if r_min:
        add('solid.chamfer', edges=[[d/2,0,0],[d/2,0,B]], distance=r_min, body='Bearing', name='Minimum bore corner chamfers')
    return cmds


def parse_build(code):
    s = parse(code)
    cmds = [dict(command='component.create', params=dict(name=s.code))]
    cmds += geometry(s.d, s.D, s.B, s.D1 if s.C else None, s.C if s.C else None, s.r_min)
    cmds += [dict(command='component.metadata.set', params=dict(component=s.code, part_number=s.code, description=s.description, material=s.material)),
             dict(command='document.metadata.set', params=dict(values=dict(part_number=s.code, description=s.description)))]
    return s, cmds
