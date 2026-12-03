"""Catalogue-only AG matched-set parsing; dimensions cite S1 printed pp.203/209/210."""
from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
import re
from runtime.table import read_csv, num

DATA = Path(__file__).resolve().parent.parent / 'data'
BLOCKS = {r['model']: {k: (v if k in ('model', 'M', 'source', 'page', 'status') else num(v))
                           for k, v in r.items()} for r in read_csv(DATA / 'blocks.csv')}
RAILS = {r['size']: {k: (v if k in ('size', 'source', 'page', 'status') else num(v))
                         for k, v in r.items()} for r in read_csv(DATA / 'rails.csv')}

class CodeError(ValueError):
    """Invalid ordering code, with an actionable reason."""

class NotModelled(CodeError):
    """An option needs dimensions or implementation beyond this parser."""

@dataclass(frozen=True)
class MatchedSet:
    code: str
    model: str
    blocks: int
    x_mount: str
    x_length: float
    y_mount: str
    y_length: float
    preload: str
    precision: str
    rails: str

    @property
    def description(self):
        from .build import DESCRIPTION
        return DESCRIPTION

    @property
    def block(self):
        return BLOCKS[self.model]


def parse(code: str) -> MatchedSet:
    raw = re.sub(r'\s+', '', code).upper()
    m = re.fullmatch(r'AG(?P<size>20|25|30)(?P<load>[CH])(?P<special>E?)'
                     r'(?P<blocks>\d+)(?P<xm>[RT])(?P<xl>\d+(?:\.\d+)?)'
                     r'(?P<xe>E?)/(?P<ym>[RT])(?P<yl>\d+(?:\.\d+)?)'
                     r'(?P<ye>E?)(?P<pre>Z0|ZA|ZB)(?P<precision>P)'
                     r'(?P<rails>IV|I{1,3})(?P<options>\+[A-Z0-9+/]+)?', raw)
    if not m:
        raise CodeError('Expected a non-interchangeable AG matched set: AG25C1R220/R220ZAPI; precision P and preload Z0/ZA/ZB required')
    d = m.groupdict()
    model = 'AG' + d['size'] + d['load']
    if model not in BLOCKS:
        raise CodeError(f'{model} has no dimension row on catalogue p.210')
    if d['special'] or d['xe'] or d['ye']:
        raise NotModelled('Special E blocks or rails require customer-specific dimensions')
    if d['options']:
        raise NotModelled('Dust protection, E2, SE and RC accessories are not implemented')
    n = int(d['blocks'])
    if n > 1:
        raise NotModelled("Only one crossing block is supported; multi-block axis arrangements require an assembly layout")
    if n < 1:
        raise CodeError('The number of blocks per rail must be positive')
    r = RAILS[d['size']]
    lengths = [float(d['xl']), float(d['yl'])]
    for axis, length in zip(('X', 'Y'), lengths):
        if not r['min_length'] <= length <= r['max_length']:
            raise CodeError(f'{axis} rail length must be within the catalogue 100..1200 mm range')
        # Standard Es only; custom E requires consultation (p.209 note 3).
        holes = (length - 2 * r['Es']) / r['P'] + 1
        if holes < 1 or abs(holes - round(holes)) > 1e-8:
            raise NotModelled(f'{axis} rail needs a nonstandard end distance; only catalogue Es is supported')
    canonical = (f"{model}{n}{d['xm']}{lengths[0]:g}/{d['ym']}{lengths[1]:g}"
                 f"{d['pre']}P{d['rails']}")
    return MatchedSet(canonical, model, n, d['xm'], lengths[0], d['ym'], lengths[1],
                      d['pre'], d['precision'], d['rails'])

TAPPED = {r['size']: dict(S=r['S'], hT=num(r['hT'])) for r in read_csv(DATA / 'tapped.csv')}
