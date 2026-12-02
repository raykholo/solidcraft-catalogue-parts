"""Table-driven MISUMI bearing housing envelopes and parametric command plans.

All product dimensions and valid combinations come from each generator's CSV.
The same feature definitions accept numbers or named SolidCraft parameters.
"""
from dataclasses import dataclass
from pathlib import Path
import re
from runtime.table import read_csv, num

ERROR = 'Unsupported bearing housing code, size or option; use a catalogue combination listed by this family'
NUMERIC = 'd D B count H W K T L fz D1 dh P A F hd cb ch z1 z2 z3 B3 fw bw fs px pz hc gw gh cd ct cfront cback c bore2 combined Lmin Lmax Smin Smax delivery_na'.split()
PARAMS = [n for n in NUMERIC if n not in ['count','combined','cfront','cback','Lmin','Lmax','Smin','Smax']]

@dataclass
class Housing:
    code: str
    d: dict
    @property
    def material(self): return self.d['material']
    @property
    def description(self):
        return f"MISUMI Economy {self.code}; {self.d['material']}; {self.d['surface']}; bearing envelopes only; omitted internals, grooves, seals and fasteners (appearance, approximate)."

class Catalogue:
    def __init__(self, folder):
        self.folder = Path(folder)
        self.rows = {r['code']: {k: num(v) if k in NUMERIC or k == 'allow_na' else v for k,v in r.items()} for r in read_csv(self.folder/'data/parts.csv')}

    def parse(self, code):
        raw=code.strip().upper(); key=raw; na=False
        if key.endswith('-NA'): key=key[:-3];na=True
        r=self.rows.get(key)
        if r is None:
            # The continuously configurable pilot family stores the size row,
            # not every integer length/position permutation.
            m=re.fullmatch(r'(.+ZZ)-(\d+)(?:-(\d+))?',key)
            if m:
                base,length,pos=m.groups(); original=self.rows.get(base)
                if original and original['Lmin']:
                    r=dict(original);length=int(length);pos=int(pos) if pos else r['Smin']
                    if not (r['Lmin']<=length<=r['Lmax'] and r['Smin']<=pos<=r['Smax'] and pos+r['T']<=length):r=None
                    else:r.update(L=length,fz=pos,z2=length-r['B'])
        if r is None or (na and not r['allow_na']):raise ValueError(ERROR)
        # A bare size is a lookup key, not an orderable configurable part.
        if r['Lmin'] and key in self.rows:raise ValueError(ERROR)
        r=dict(r);r['delivery_na']=int(na)
        return Housing(raw,r)

    def parse_build(self, code):
        part=self.parse(code)
        return part, commands(part)

def features(r, symbolic=False):
    """Feature groups with row-specific suppression; no product dimensions here."""
    from runtime.parametric.build import Unit
    v={k:k if symbolic else r[k] for k in PARAMS}
    def e(s):
        if symbolic:return s
        # Expressions are fixed source strings; user text never reaches eval.
        from math import sqrt
        return eval(s,{'__builtins__':{},'sqrt':sqrt},v)
    def cmd(name,**p):return {'command':name,'params':p}
    units=[]
    def unit(name,cs,temp=False):
        units.append(Unit(cs,[name],temp))
    def cylinder(name,diameter,height,z,operation='cut',body='Housing',temp=False,x=0,y=0,axis='Z'):
        p=dict(diameter=diameter,height=height,base=[x,y,z],axis=axis,operation=operation,name=name)
        if operation=='new':p['body_name']=body
        else:p['targets']=[body]
        unit(name,[cmd('solid.cylinder',**p)],temp)
    tee=r['shape']=='tee'
    if tee:
        points=[['-fw/2',0],['fw/2',0],['fw/2','fs'],['bw/2','fs'],['bw/2','H'],['-bw/2','H'],['-bw/2','fs'],['-fw/2','fs']]
        unit('Housing',[cmd('sketch.create',plane='XY',name='Profile'),cmd('sketch.line',points=[[e(x) if isinstance(x,str) else x,e(y) if isinstance(y,str) else y] for x,y in points],closed=True),cmd('sketch.finish'),cmd('solid.extrude',distance=v['L'],body_name='Housing',name='Housing')])
    else:
        cylinder('Housing',v['H'],v['T'],v['fz'],operation='new')
        # Circle H clipped to width W, or the square K standing on a corner.
        # Alternative cuts are temporary so they never affect each other when drawn.
        for sign in (-1,1):
            name=f'Compact flat {sign}'
            unit(name,[cmd('solid.box',length=v['H'],width=e('H+2'),height=v['T'],corner=[e('W/2') if sign==1 else e('-W/2-H'),e('-H/2-1'),v['fz']],operation='cut',targets=['Housing'],name=name)],True)
        for sx,sy in [(1,1),(1,-1),(-1,1),(-1,-1)]:
            name=f'Square flat {sx} {sy}'; sketch=name+' sketch'
            pts=[[e(f'{sx}*K/sqrt(2)'),0],[e(f'{sx}*(H+K)'),0],[e(f'{sx}*(H+K)'),e(f'{sy}*(H+K)')],[0,e(f'{sy}*(H+K)')],[0,e(f'{sy}*K/sqrt(2)')]] if symbolic else None
            if not symbolic:
                from math import sqrt
                a=r['K']/sqrt(2);b=r['H']+r['K'];pts=[[sx*a,0],[sx*b,0],[sx*b,sy*b],[0,sy*b],[0,sy*a]]
            unit(name,[cmd('sketch.create',plane={'origin':[0,0,v['fz']],'x_dir':[1,0,0],'y_dir':[0,1,0]},name=sketch),cmd('sketch.line',points=pts,closed=True),cmd('sketch.finish'),cmd('solid.extrude',distance=v['T'],operation='cut',targets=['Housing'],name=name)],True)
        cylinder('Pilot barrel',v['D1'],v['L'],0,operation='join',temp=True)
    # Bore through the housing, with separate seats for every bearing envelope.
    cy=v['hc'] if tee else 0
    cylinder('Shoulder bore',v['dh'],e('L+2'),-1,y=cy)
    for i in range(1,int(r['count'])+1):
        width=v['B3'] if i==3 else v['B']; start=v[f'z{i}']
        cylinder(f'Seat {i}',v['D'],width,start,y=cy,temp=True)
    if r['combined']:
        cylinder('Thrust seat',v['cd'],v['ct'],e('z1+B-ct'),temp=True)
    if tee:
        for sx in (-1,1):
            for sz in (-1,1):
                name=f'Mount {sx} {sz}'
                cylinder(name,v['hd'],e('fs+2'),e('L/2') if not symbolic and not r['pz'] else e(f'L/2+{sz}*pz/2'),x=e(f'{sx}*px/2'),y=-1,axis='Y',temp=True)
        unit('Key groove',[cmd('solid.box',length=v['gw'],width=v['gh'],height=v['L'],corner=[e('-gw/2'),0,0],operation='cut',targets=['Housing'],name='Key groove')],True)
    else:
        # Four cardinal mounting holes for round/square, four rectangle corners
        # for compact; a zero F suppresses two of the compact pairs.
        for kind in ('cardinal','compact'):
            for i in range(4):
                if kind=='cardinal':
                    if r['shape']=='round45':
                        sx=-1 if i<2 else 1;sy=-1 if i%2==0 else 1
                        x=e(f'{sx}*P/(2*sqrt(2))');y=e(f'{sy}*P/(2*sqrt(2))')
                    else:x=[e('P/2'),0,e('-P/2'),0][i];y=[0,e('P/2'),0,e('-P/2')][i]
                else:
                    sx=-1 if i<2 else 1;sy=-1 if i%2==0 else 1
                    x=e(f'{sx}*F/2');y=e(f'{sy}*A/2')
                for cb in (False,True):
                    name=f'{kind} {i} '+('counterbore' if cb else 'hole')
                    cylinder(name,v['cb'] if cb else v['hd'],v['ch'] if cb else v['T'],e('fz+T-ch') if cb else v['fz'],x=x,y=y,temp=True)
    for i in range(1,int(r['count'])+1):
        body=f'Bearing {i}';width=v['B3'] if i==3 else v['B']
        # Create + bore belong to one suppression unit, so no dangling cutter remains.
        cs=[cmd('sketch.create',plane={'origin':[0,cy,v[f'z{i}']],'x_dir':[1,0,0],'y_dir':[0,1,0]},name=body+' profile'),cmd('sketch.circle.center',center=[0,0],diameter=v['D']),cmd('sketch.circle.center',center=[0,0],diameter=v['d']),cmd('sketch.finish'),cmd('solid.extrude',distance=width,operation='new',body_name=body,name=body)]
        if r['combined'] and i==1:
            pts=[['d/2','z1'],['D/2','z1'],['D/2','z1+B-ct'],['cd/2','z1+B-ct'],['cd/2','z1+B'],['d/2','z1+B']]
            cs=[cmd('sketch.create',plane='XZ',name=body+' profile'),cmd('sketch.line',points=[[e(x),e(z)] for x,z in pts],closed=True),cmd('sketch.finish'),cmd('solid.revolve',axis='z',body_name=body,name=body)]
        unit(body,cs,True)
    # Covers are intentionally simple annular envelopes, with catalogue OD/width.
    for side in ('front','back'):
        name='Cover '+side;z=v['L'] if side=='front' else e('-ct')
        unit(name,[cmd('sketch.create',plane={'origin':[0,cy,z],'x_dir':[1,0,0],'y_dir':[0,1,0]},name=name+' profile'),cmd('sketch.circle.center',center=[0,0],diameter=v['cd']),cmd('sketch.circle.center',center=[0,0],diameter=v['bore2']),cmd('sketch.finish'),cmd('solid.extrude',distance=v['ct'],operation='new',body_name=name,name=name)],True)

    return units

def suppression(r):
    keep={'Housing','Shoulder bore'}
    n=int(r['count'])
    keep.update(f'Seat {i}' for i in range(1,n+1));keep.update(f'Bearing {i}' for i in range(1,n+1))
    if r['shape']=='tee':
        for sx in (-1,1):
            for sz in (-1,1):
                if r['pz'] or sz==-1:keep.add(f'Mount {sx} {sz}')
        if r['gw']:keep.add('Key groove')
    else:
        if r['D1']:keep.add('Pilot barrel')
        if r['shape']=='compact':keep.update(f'Compact flat {s}' for s in (-1,1))
        if r['shape']=='square':keep.update(f'Square flat {sx} {sy}' for sx,sy in [(1,1),(1,-1),(-1,1),(-1,-1)])
        kind='compact' if r['shape']=='compact' else 'cardinal'
        for i in range(4):
            if kind=='compact' and not r['F'] and i>=2:continue
            keep.add(f'{kind} {i} hole')
            if r['cb']:keep.add(f'{kind} {i} counterbore')
    if r['combined']:keep.add('Thrust seat')
    if r['cfront']:keep.add('Cover front')
    if r['cback']:keep.add('Cover back')
    return keep

def commands(part):
    r=part.d;keep=suppression(r)
    cs=[{'command':'component.create','params':{'name':part.code}}]
    for u in features(r):
        if u.names[0] in keep:cs+=u.cmds
    cs += [{'command':'component.metadata.set','params':{'component':part.code,'part_number':part.code,'description':part.description,'material':part.material}}, {'command':'document.metadata.set','params':{'values':{'part_number':part.code,'description':part.description}}}]
    return cs
