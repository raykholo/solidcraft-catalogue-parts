"""Catalogue-driven straight roller chain; X is travel, Z is pin axis."""
import re
from dataclasses import dataclass
from pathlib import Path
from runtime.table import read_csv

DATA = Path(__file__).resolve().parent.parent / 'data'
def rows(name):
    return {r['number']: {k: (float(v) if v and k not in ('number','source','page','status') else v)
                           for k,v in r.items()} for r in read_csv(DATA / name)}
CHAINS = rows('chains.csv')
ATTACH = rows('attachments.csv')
APPEARANCE = rows('appearance.csv')
APP = ' (appearance, approximate)'
class CodeError(ValueError): pass
@dataclass
class Chain:
    code: str
    number: str
    links: int
    kind: str
    spec: dict
    @property
    def description(self):
        return f'MISUMI steel chain {self.number}, {self.links} pitches, straight layout; {self.kind}'

def parse(code):
    c = code.strip().upper()
    m = re.fullmatch(r'(C-CHE[LT]?|E-JNT-[LT])(25|35|40|50|60|80|06B|08B|10B|16B|20B)(?:-(\d+))?', c)
    if not m:
        raise CodeError('Expected C-CHE<number>-<links>, C-CHEL/T<number>-<links> or E-JNT-L/T<number>; offset and other options are unsupported')
    typ, number, ns = m.groups()
    joint = typ.startswith('E-JNT')
    attached = typ != 'C-CHE'
    table = ATTACH if attached else CHAINS
    if number not in table: raise CodeError('Chain number is not listed for this type')
    r = dict(table[number])
    if joint:
        if ns: raise CodeError('Joint links do not take a link count')
        n = 1
    else:
        if ns is None: raise CodeError('Number of links is required')
        n = int(ns)
        if attached:
            if n != int(r['fixed']): raise CodeError('Attachment chains are offered only in the printed fixed link count')
        elif n < r['min_links'] or n > r['max_links'] or n % int(r['step']):
            raise CodeError('Link count must be in the printed range and in two-link increments; No.25 is fixed at 240')
    if number == '16B': r['t'] = APPEARANCE[number]['t']
    if attached:
        # The attachment page does not dimension rollers, pins or plate height.
        # Use the plain-chain row where supplied, otherwise illustration ratios.
        base = dict(CHAINS.get(number, {}))
        for key in ('roller', 'pin', 'height', 'inner'):
            r[key] = base.get(key, r['C'] if key == 'inner' else APPEARANCE.get(number, {}).get(key))
        r['min_links'] = r['max_links'] = n
    return Chain(c, number, n, ('joint-' if joint else '') + (typ[-1] if attached else 'plain'), r)

def commands(e):
    """Both forms share a two-pitch seed and the same expression-driven pattern."""
    out=[]
    def add(c, **kw): out.append({'command':c,'params':kw})
    add('component.create', name=e.code)
    r=e.spec
    for k in ('pitch','roller','pin','inner','height','t','L1','L2'):
        add('parameters.add', name=k, expression=str(r[k]), unit='mm')
    add('parameters.add', name='links', expression=str(e.links), unit='')
    # Expressions in both forms preserve topology and make saved models editable.
    def cyl(name, d, h, x, z):
        add('solid.cylinder', diameter=d, height=h, base=[x,0,z], axis='Z', name=name, body_name=name)
    seeds=[]
    count = 1 if e.kind.startswith('joint') else 2
    for i in range(count):
        x=f'{i} * pitch'
        for label,d,h,z in [('Roller','roller','inner','-inner/2'),('Pin','pin','L1+L2','-L1')]:
            name=f'{label} {i+1}'
            if e.number in ('50','60'): name+=APP
            cyl(name,d,h,x,z); seeds.append(name)
        for side in (-1,1):
            name=f'Plate {i+1} {side}'+APP
            z = 'inner/2' if side==1 else '-inner/2-t'
            if i%2: z = 'inner/2+t' if side==1 else '-inner/2-2*t'
            add('solid.box', length='pitch', width='height', height='t',
                corner=[x,'-height/2',z], name=name, body_name=name)
            seeds.append(name)
    if e.kind != 'plain':
        for k in ('C','X','Y','N','d'):
            add('parameters.add',name=k,expression=str(r[k]),unit='mm')
        for side in ([1,-1] if e.kind.endswith('T') else [1]):
            name=f'Attachment {side}'+APP
            y='C/2' if side==1 else '-Y'
            add('solid.box',length='N',width='Y-C/2',height='t',corner=['pitch/2-N/2',y,'inner/2'],name=name,body_name=name)
            add('solid.cylinder',diameter='d',height='t',base=['pitch/2',f'{side}*X','inner/2'],axis='Z',operation='cut',targets=[name],name=f'Attachment hole {side}')
            seeds.append(name)
    if count==2:
        add('solid.pattern.rectangular',bodies=seeds,dir1=[1,0,0],count1='links/2',spacing1='2*pitch',name='Repeated pitches')
    add('component.metadata.set',component=e.code,part_number=e.code,description=e.description,material='Steel')
    add('document.metadata.set',values={'part_number':e.code,'description':e.description})
    return out

def parse_build(code):
    e=parse(code)
    return e,commands(e)
