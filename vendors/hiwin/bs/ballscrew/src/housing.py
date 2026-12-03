"""HIWIN FSW single flanged nut with unmachined nominal screw shaft.

Catalogue S99TE22-2009 p.39,58-60,158. The shared parametric harness uses
module name housing; the part built here is a ballscrew assembly.
"""
from dataclasses import dataclass
from pathlib import Path
import re
import math
from runtime.table import read_csv, num

DATA = Path(__file__).resolve().parents[1] / 'data'
ROWS = {r['key']: {k: num(v) for k,v in r.items()} for r in read_csv(DATA / 'nuts.csv')}
SHAPE = 'Expected 1R<diameter>-<lead><turns>-FSW-<thread length>-<total length>-<deviation>; only unmachined, single-start, right-hand FSW is supported'
MISSING = 'FSW model is not tabulated for the selected manufacturing process'
ENDS = 'Unequal thread and total lengths require end machining; not supported'
LENGTH = 'Shaft length must be positive and contain the complete nut'
CODE = re.compile(r'^1R(\d+-\d+(?:\.\d+)?[ABC]\d+)-FSW-(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?)$')

class CodeError(ValueError):
    """Unsupported ordering code, with an actionable refusal."""

@dataclass
class Ballscrew:
    code: str
    d: dict
    length: float
    deviation: float

    @property
    def nut_z(self): return (self.length - self.d['L']) / 2
    @property
    def description(self):
        return f"HIWIN FSW {self.d['manufacturing']} ballscrew {self.code}; nominal unmachined shaft and single flanged nut. Nut position and bore (appearance, approximate). Ball circuits, grooves, tubes, wipers and oil hole omitted. Lead deviation is ordering metadata, not simulated."


def parse(code, rolled=False):
    # The trailing word is the parametric package's build-option adapter, not
    # part of the manufacturer's model number. codes.txt uses the rolled flag.
    code=code.strip()
    if code.lower().endswith(' rolled'):
        rolled=True; code=code[:-7].strip()
    m=CODE.fullmatch(code.upper())
    if not m: raise CodeError(SHAPE)
    model,thread,total,deviation=m.groups()
    d=ROWS.get(('rolled' if rolled else 'ground')+'-'+model)
    if d is None: raise CodeError(MISSING)
    a,b,e=map(float,(thread,total,deviation))
    if not all(math.isfinite(v) for v in (a,b,e)): raise CodeError(SHAPE)
    if a!=b: raise CodeError(ENDS)
    if b<d['L'] or b<=0: raise CodeError(LENGTH)
    canonical=f"1R{model}-FSW-{a:g}-{b:g}-{e:g}"
    return Ballscrew(canonical,d,b,e)


def geometry(d, length, nut_z, symbolic=False):
    """Same topology in Python and parametric forms; dimensions from tables."""
    cmds=[]
    def add(c,**p): cmds.append({'command':c,'params':p})
    def val(k): return k if symbolic else d[k]
    def expr(s,n): return s if symbolic else n
    z=nut_z
    add('solid.cylinder',diameter=val('d'),height=length,base=[0,0,0],axis='Z',name='Screw shaft',body_name='Screw shaft')
    add('solid.cylinder',diameter=val('F'),height=val('T'),base=[0,0,z],axis='Z',name='Nut flange',body_name='Ball nut')
    add('solid.cylinder',diameter=val('D'),height=val('S'),base=[0,0,expr('nut_z + T',z+d['T'] if not symbolic else 0)],axis='Z',operation='join',targets=['Ball nut'],name='Nut pilot')
    add('solid.cylinder',diameter=expr('D - body_reduction_min',d['D']-d['body_reduction_min']),height=expr('L - T - S',d['L']-d['T']-d['S']),base=[0,0,expr('nut_z + T + S',z+d['T']+d['S'] if not symbolic else 0)],axis='Z',operation='join',targets=['Ball nut'],name='Nut barrel')
    add('solid.cylinder',diameter=val('d'),height=val('L'),base=[0,0,z],axis='Z',operation='cut',targets=['Ball nut'],name='Nut bore (appearance, approximate)')
    for i in range(int(d['hole_count'])):
        angle=math.radians(d['hole_angle']+i*360/d['hole_count'])
        x,y=d['E']/2*math.cos(angle),d['E']/2*math.sin(angle)
        px=expr(f'E / 2 * {math.cos(angle):.17g}',x)
        py=expr(f'E / 2 * {math.sin(angle):.17g}',y)
        add('solid.cylinder',diameter=val('X'),height=val('T'),base=[px,py,z],axis='Z',operation='cut',targets=['Ball nut'],name=f'Mounting hole {i+1}')
        add('solid.cylinder',diameter=val('Y'),height=val('Z'),base=[px,py,z],axis='Z',operation='cut',targets=['Ball nut'],name=f'Counterbore {i+1}')
    return cmds


def commands(s):
    return [{'command':'component.create','params':{'name':s.code}}]+geometry(s.d,s.length,s.nut_z)+[
        {'command':'component.metadata.set','params':{'component':s.code,'part_number':s.code,'description':s.description}},
        {'command':'document.metadata.set','params':{'values':{'part_number':s.code,'description':s.description}}}]


def parse_build(code,rolled=False):
    s=parse(code,rolled=rolled)
    return s,commands(s)
