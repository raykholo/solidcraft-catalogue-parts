"""Catalogue driven ball spline envelopes shared by the ten end families."""
from dataclasses import dataclass, field
from pathlib import Path
import math
import re
from runtime.table import read_csv, num

MATERIAL = 'Shaft: SUJ2 equivalent; nut: SCR420 equivalent; 58HRC~; grade N'
DESCRIPTION = ('MISUMI Economy ball spline nominal envelope. '+MATERIAL+'. '
               'Spline tracks, keys, seals and lubrication details omitted (appearance, approximate). '
               'Nut axial placement (appearance, approximate).')
SHAPE_ERROR = 'Expected catalogue type, integer diameter and length, followed by the printed end fields'

class CodeError(ValueError):
    """An unsupported code, with a user facing reason."""


def tables(data):
    rows = [{k:num(v) for k,v in r.items()} for r in read_csv(Path(data)/'sizes.csv')]
    rules = {r['name']:num(r['value']) for r in read_csv(Path(data)/'rules.csv')}
    return rows, rules

@dataclass
class Spline:
    code: str
    row: dict
    L: int
    M: int = 0
    N: int = 0
    P: int = 0
    F: int = 0
    Q: int = 0
    E: int = 0
    B: int = 0
    nuts: int = 1
    plated: bool = False
    rules: dict = field(default_factory=dict)

    @property
    def description(self):
        return DESCRIPTION + (' Nickel plating (appearance, approximate).' if self.plated else '')

    @property
    def key(self):
        return self.row['type']+str(self.row['D'])

    def values(self):
        p={k: self.row[k] for k in ('D','d','D1','L1','D2','H','pcd','X','Y','Z')}
        p.update({k:getattr(self,k) for k in ('L','M','N','P','F','Q','E','B','nuts')})
        p['tap_factor']=self.rules.get('tap_depth_factor',0)
        p['plated']=int(self.plated)
        p['hole_angle']=self.rules['hole_angle']
        p['hole_count']=self.rules['hole_count']
        return p


def parse(code, data):
    c=code.strip().upper()
    match=re.fullmatch(r'(E-B[SK][SHFJDBK][SM])(\d+)-(\d+)((?:-[A-Z0-9]+)*)',c)
    if not match: raise CodeError(SHAPE_ERROR)
    typ,ds,ls,tail=match.groups()
    rows,rules=tables(data)
    r=next((r for r in rows if r['type']==typ and r['D']==int(ds)),None)
    if r is None: raise CodeError('No catalogue row for this type and diameter')
    b=Spline(c,r,int(ls),rules=rules)
    if not r['lmin']<=b.L<=r['lmax']: raise CodeError('Length outside the catalogue range')
    tokens=tail.split('-')[1:]
    kind=r['kind']
    fields={'plain':[], 'one-tapped':['M'], 'both-tapped':['M','N'],
            'one-stepped':['P','F'], 'both-stepped':['P','F','Q','E'],
            'threaded':['P','F','M','B'], 'threaded-tapped':['P','F','M','B','N']}[kind]
    for k in fields:
        if not tokens or not re.fullmatch(k+r'\d+',tokens[0]):
            raise CodeError('Required end option '+k+' is missing or out of order')
        setattr(b,k,int(tokens.pop(0)[len(k):]))
    for k in fields:
        value=getattr(b,k)
        selection = r['steps'] if k in ('P','Q') else r['external'] if k=='M' and 'threaded' in kind else r['threads'] if k in ('M','N') else None
        if selection is not None and str(value) not in str(selection).split('|'):
            raise CodeError(k+' is not in the catalogue selection for this diameter')
    if b.F:
        minimum=rules['threaded_step_min'] if 'threaded' in kind else rules['step_min']
        for diameter,length in [(b.P,b.F)]+([(b.Q,b.E)] if b.Q else []):
            maximum=rules['special_length_max'] if diameter==rules['special_diameter'] else diameter*rules['step_length_factor']
            if not minimum<=length<=maximum: raise CodeError('Step length outside the catalogue range')
    elif 'P' in fields:
        raise CodeError('Step length outside the catalogue range')
    if 'threaded' in kind:
        maximum=rules['special_length_max'] if b.M==rules['special_diameter'] else b.M*rules['step_length_factor']
        if not rules['thread_length_min']<=b.B<=maximum or b.F<b.B+rules['shoulder_margin']:
            raise CodeError('Thread length must satisfy the catalogue B range and F >= B + 2')
        if b.M>b.P: raise CodeError('External thread diameter M must not exceed P')
    seen=set()
    for t in tokens:
        if t in seen: raise CodeError('Duplicate alteration '+t)
        seen.add(t)
        if t not in ('NTW','NKR'): raise CodeError('Unsupported alteration '+t)
    b.nuts=2 if 'NTW' in seen else 1
    b.plated='NKR' in seen
    if b.F+b.E+b.nuts*r['L1']>b.L:
        raise CodeError('The unmachined shaft span must accommodate the selected nuts')
    return b


def geometry(p, kind, symbolic=False, nut_shapes=None):
    """Same profile/feature construction for numeric Python and expression based .sc.

    nut_shapes selects the straight/round profile alternatives during model creation.
    All values are supplied by catalogue rows or ordering fields.
    """
    cmds=[]
    def ex(s):
        if not isinstance(s,str): return s
        if symbolic: return s
        return eval(s.replace(' deg',''),{'__builtins__':{}},dict(p,sqrt=math.sqrt,cos=lambda a:math.cos(math.radians(a)),sin=lambda a:math.sin(math.radians(a))))
    def value(x):
        return [value(v) for v in x] if isinstance(x,list) else ex(x)
    def add(command,**params):
        cmds.append(dict(command=command,params=params))
    def revolve(name,pts):
        add('sketch.create',plane='XY',name=name+' profile')
        add('sketch.line',points=value(pts),closed=True)
        add('sketch.finish')
        add('solid.revolve',axis='x',name=name,body_name=name)
    # Joined coaxial cylinders avoid zero-length sketch edges when a selected
    # external thread has the same nominal diameter as its shoulder P.
    add('solid.cylinder',diameter=ex('D'),height=ex('L-F-E'),base=value(['F','0','0']),
        axis='X',operation='new',body_name='Shaft',name='Shaft')
    if 'stepped' in kind or 'threaded' in kind:
        add('solid.cylinder',diameter=ex('P'),height=ex('F-B'),base=value(['B','0','0']),
            axis='X',operation='join',targets=['Shaft'],name='Left step')
    if kind=='both-stepped':
        add('solid.cylinder',diameter=ex('Q'),height=ex('E'),base=value(['L-E','0','0']),
            axis='X',operation='join',targets=['Shaft'],name='Right step')
    if 'threaded' in kind:
        add('solid.cylinder',diameter=ex('M'),height=ex('B'),base=[0,0,0],
            axis='X',operation='join',targets=['Shaft'],name='Thread blank')
    # Hollow and solid are separate families; this never needs a zero-bore cut.
    if p.get('d',0)>0:
        add('solid.cylinder',diameter=ex('d'),height=ex('L'),base=[0,0,0],axis='X',
            operation='cut',targets=['Shaft'],name='Hollow bore')
    if nut_shapes is None:
        nut_shapes=[(i, bool(p['D2'])) for i in range(1,int(p['nuts'])+1)]
    for i,flange in nut_shapes:
        # The centre lies in the unmachined length, equally spaced for NTW.
        x=f'(F + (L-F-E)*{i}/(nuts+1) - L1/2)'
        name=f'Nut{i}'+('Round' if flange else 'Straight')
        pts=[[x,'D/2'],[x+'+L1','D/2'],[x+'+L1','D1/2']]
        if flange: pts += [[x+'+H','D1/2'],[x+'+H','D2/2'],[x,'D2/2']]
        else: pts += [[x,'D1/2']]
        revolve(name,pts)
        if flange:
            # Catalogue axes are at 45 degrees, four holes equally spaced.
            for j in range(1,int(p['hole_count'])+1):
                angle=f'(hole_angle+{j-1}*360 deg/hole_count)'
                add('solid.hole',position=value([x,'pcd/2*cos'+angle,'pcd/2*sin'+angle]),
                    diameter=ex('X'),type='counterbore',cb_diameter=ex('Y'),cb_depth=ex('Z'),depth=ex('H'),
                    targets=[name],name=f'{name} mounting {j}')
    return cmds


def thread_commands(b):
    p=b.values(); out=[]
    def add(command,**params): out.append(dict(command=command,params=params))
    k=b.row['kind']
    for label,m,x in [('Left',b.M,0),('Right',b.N,b.L)]:
        if m and (label=='Right' or k in ('one-tapped','both-tapped')):
            add('solid.hole',position=[x,0,0],thread=f'M{m}',depth=b.rules['tap_depth_factor']*m,
                targets=['Shaft'],name=label+' tap')
    if 'threaded' in k:
        add('solid.thread',face=[b.B/2,b.M/2,0],designation=f'M{b.M}',extent='length',length=b.B,
            **{'from':[0,b.M/2,0]},name='External thread')
    return out


def commands(b):
    return ([dict(command='component.create',params=dict(name=b.code))]
            +geometry(b.values(),b.row['kind'])+thread_commands(b)
            +[dict(command='component.metadata.set',params=dict(component=b.code,part_number=b.code,description=b.description,material=MATERIAL)),
              dict(command='document.metadata.set',params=dict(values=dict(part_number=b.code,description=b.description)))])
