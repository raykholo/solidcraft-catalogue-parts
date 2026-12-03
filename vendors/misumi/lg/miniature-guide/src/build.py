"""Catalogue-driven miniature rail sets; no vendor geometry."""
from pathlib import Path
from types import SimpleNamespace
import math
import re
from runtime.table import read_csv, num


class CodeError(ValueError):
    """An ordering code this generator refuses (the message says why)."""

HERE = Path(__file__).resolve().parents[1]
WIDE = HERE.name == 'miniature-wide-guide'
PREFIX = 'E-[GS]MLG' + ('W' if WIDE else '')

def parse(code):
    code = code.strip().upper()
    m = re.fullmatch(PREFIX + r'(7|9|12|15)([SH]?)-(\d+)((?:-[A-Z0-9.]+)*)', code)
    if not m:
        raise CodeError('expected catalogue set code')
    size, style, length, tail = m.groups()
    rows = {r['key']: {k: num(v) for k, v in r.items()} for r in read_csv(HERE / 'data/dimensions.csv')}
    d = rows.get(size + style)
    if d is None:
        raise CodeError('block style is not offered in this family')
    if tail not in ('', '-ZF', '-Z1', '-Z2'):
        raise CodeError('unsupported alteration: only ZF, Z1 and Z2 preload metadata are supported')
    length = int(length)
    if not d['min_length'] <= length <= d['max_length']:
        raise CodeError('length outside catalogue range')
    holes = max(2, math.ceil((length - d['E_threshold']) / d['P']) + 2)
    return SimpleNamespace(code=code, description=description(code), d=d, length=length, holes=holes,
                           end=(length - (holes - 1) * d['P']) / 2)

def description(code):
    return 'MISUMI Economy miniature guide; '+code+'; plain caps and channel (appearance, approximate)'

def material(code):
    return 'Stainless steel block; '+('stainless steel rail' if code.startswith('E-S') else 'carbon steel rail, vacuum chromium plated')

def commands(s):
    d = s.d
    c = []
    def add(cmd, **p): c.append({'command': cmd, 'params': p})
    add('component.create', name=s.code)
    add('solid.box', length=s.length, width=d['WR'], height=d['HR'], corner=[0,-d['WR']/2,0], operation='new', body_name='Rail', name='Rail')
    ys = [-d['WB']/2,d['WB']/2] if d['WB'] else [0]
    for j,y in enumerate(ys):
        nm=f'Rail holes {j}'
        add('sketch.create', plane={'origin':[0,0,d['HR']],'x_dir':[1,0,0],'y_dir':[0,1,0]}, name=nm)
        add('sketch.point', point=[s.end,y]); add('sketch.finish')
        add('solid.hole', sketch=nm, diameter=d['d'], type='counterbore', cb_diameter=d['D'], cb_depth=d['h'], targets=['Rail'], name=nm+' first')
        add('solid.pattern.rectangular', features=[nm+' first'], dir1=[1,0,0], count1=s.holes, spacing1=d['P'], name=nm+' pattern')
    add('solid.box', length=d['L1'], width=d['W'], height=d['H']-d['H1'], corner=[s.length/2-d['L1']/2,-d['W']/2,d['H1']], operation='new',body_name='Block',name='Block')
    add('solid.box', length=d['L1']+2,width=d['WR'],height=d['HR']-d['H1'],corner=[s.length/2-d['L1']/2-1,-d['WR']/2,d['H1']],operation='cut',targets=['Block'], name='Channel (appearance, approximate)')
    add('sketch.create',plane={'origin':[0,0,d['H']],'x_dir':[1,0,0],'y_dir':[0,1,0]},name='Mounting')
    for x in ([-d['C']/2,d['C']/2] if d['C'] else [0]):
        for y in [-d['B']/2,d['B']/2]:add('sketch.point',point=[s.length/2+x,y])
    add('sketch.finish')
    add('solid.hole',sketch='Mounting',thread=d['thread'],depth=d['depth'],targets=['Block'],name='Mounting threads')
    for side in [-1,1]:
        nm=f'End {side} (appearance, approximate)'
        cap=(d['L2']-d['L1'])/2
        x=s.length/2 + (d['L1']/2 if side==1 else -d['L2']/2)
        add('solid.box',length=cap,width=d['W'],height=d['H']-d['H1'],corner=[x,-d['W']/2,d['H1']],operation='new',body_name=nm,name=nm)
        add('solid.box',length=cap+2,width=d['WR'],height=d['HR']-d['H1'],corner=[x-1,-d['WR']/2,d['H1']],operation='cut',targets=[nm],name=nm+' channel')
    add('component.metadata.set',component=s.code,part_number=s.code,description=description(s.code),material=material(s.code))
    add('document.metadata.set',values={'part_number':s.code,'description':description(s.code)})
    return c

def parse_build(code):
    s=parse(code)
    return s,commands(s)
