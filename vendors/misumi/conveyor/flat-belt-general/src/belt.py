"""Catalogue endless belts; circular storage layout is appearance, approximate."""
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
import math
import re
from runtime.table import read_csv

class CodeError(ValueError):
    """Ordering code refused with an explanation."""

TYPES = {r['type']: r for r in read_csv(Path(__file__).resolve().parents[1] / 'data/types.csv')}
@dataclass
class Belt:
    code: str
    type: str
    W: int
    L: Decimal
    thickness: float
    material: str
    @property
    def description(self):
        return f"MISUMI {self.type}, width {self.W} mm, inner circumference {self.L} m, thickness {self.thickness:g} mm; circular storage layout (appearance, approximate)"

def parse(code):
    code = code.strip().upper()
    m = re.fullmatch(r'([A-Z]+)-(\d+)-(\d+(?:\.\d+)?)', code)
    if not m or m[1] not in TYPES:
        raise CodeError('Expected a supported catalogue type-W-L; no extra options are supported')
    r = TYPES[m[1]]; w = int(m[2]); length = Decimal(m[3])
    if not int(r['width_min']) <= w <= int(r['width_max']):
        raise CodeError('Width must be 10..500 mm in 1 mm increments')
    if not Decimal(r['length_min']) <= length <= Decimal(r['length_max']) or length % Decimal(r['length_step']):
        raise CodeError('Inner circumference must be 0.70..20.00 m in 0.01 m increments')
    return Belt(code, m[1], w, length, float(r['thickness']), r['material'])

def geometry(width, inner, thickness):
    return [
        {'command':'solid.cylinder', 'params':dict(diameter=f'({inner}) / pi + 2 * ({thickness})', height=width, base=[0,0,0], axis='Z', operation='new', body_name='Belt', name='Belt (appearance, approximate)')},
        {'command':'solid.cylinder', 'params':dict(diameter=f'({inner}) / pi', height=width, base=[0,0,0], axis='Z', operation='cut', targets=['Belt'], name='Inner circumference')}]

def commands(s):
    return [{'command':'component.create','params':{'name':s.code}}] + geometry(str(s.W), str(s.L * 1000), str(s.thickness)) + [
        {'command':'component.metadata.set','params':dict(component=s.code,part_number=s.code,description=s.description,material=s.material)},
        {'command':'document.metadata.set','params':{'values':dict(part_number=s.code,description=s.description)}}]

def parse_build(code):
    s = parse(code)
    return s, commands(s)
