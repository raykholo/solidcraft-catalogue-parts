"""Flat belt pulleys from published catalogue tables."""
from dataclasses import dataclass
from pathlib import Path
from runtime.table import read_csv,num
class CodeError(ValueError): pass
ROWS={r['key']:{k:num(v) for k,v in r.items()} for r in read_csv(Path(__file__).resolve().parents[1]/'data/sizes.csv')}
@dataclass
class Roller:
    code: str
    row: dict
    @property
    def description(self): return 'MISUMI flat belt hub pulley; crown interpolation, lining and knurl surface (appearance, approximate)'
    @property
    def material(self): return self.row['material']
def parse(code):
    code=code.strip().upper()
    if code not in ROWS: raise CodeError('Select a printed pulley type, diameter, bore specification and width combination; unsupported alterations are rejected')
    return Roller(code,ROWS[code])
def geometry(v):
    D,d,T,L,ell,e1,D1,M,H,F,lip,b,t=[str(v[k]) for k in ('D','d','T','L','ell','e1','D1','M','H','F','lip','b','t')]
    def c(command,**params): return dict(command=command,params=params)
    # Flanges are separate additive features so the crown configuration can suppress them.
    pts=[[0,f'{d}/2'],[0,f'{D}/2-{H}'],[f'{L}/2',f'{D}/2'],[L,f'{D}/2-{H}'],[L,f'{D1}/2'],[f'{L}+{ell}',f'{D1}/2'],[f'{L}+{ell}',f'{d}/2']]
    cmds=[c('sketch.create',plane='XY',name='Profile'),c('sketch.line',points=pts,closed=True),c('sketch.finish'),c('solid.revolve',axis='x',name='Pulley (appearance, approximate crown interpolation)',body_name='Pulley')]
    for name,x in [('Flange left','0'),('Flange right',f'{L}-{lip}')]:
        pts=[[x,f'{d}/2'],[x,f'{D}/2+{F}'],[f'{x}+{lip}',f'{D}/2+{F}'],[f'{x}+{lip}',f'{d}/2']]
        cmds += [c('sketch.create',plane='XY',name=name+' profile'),c('sketch.line',points=pts,closed=True),c('sketch.finish'),c('solid.revolve',axis='x',operation='join',targets=['Pulley'],name=name)]
    plane=dict(origin=[0,0,0],x_dir=[0,1,0],y_dir=[0,0,1])
    pts=[[f'-{b}/2',0],[f'{b}/2',0],[f'{b}/2',f'{d}/2+{t}'],[f'-{b}/2',f'{d}/2+{t}']]
    cmds += [c('sketch.create',plane=plane,name='Keyway profile'),c('sketch.line',points=pts,closed=True),c('sketch.finish'),c('solid.extrude',distance=f'{L}+{ell}',operation='cut',targets=['Pulley'],name='Keyway')]
    from math import sin,cos,pi
    for angle in [0,120]:
        y,z=cos(angle*pi/180),sin(angle*pi/180)
        cmds.append(c('solid.hole',position=[f'{L}+{e1}',f'{D1}/2*{y}',f'{D1}/2*{z}'],direction=[0,-y,-z],thread='M'+M,depth=f'({D1}-{d})/2',targets=['Pulley'],name='Tap '+str(angle)+' M'+M))
    return cmds
def commands(s):
    raw=geometry(s.row); cmds=raw[:4]
    if not s.row['crown']:cmds+=raw[4:12]
    if s.row['keyed']:cmds+=raw[12:16]
    cmds+=raw[16:]
    return [dict(command='component.create',params=dict(name=s.code))]+cmds+[dict(command='component.metadata.set',params=dict(component=s.code,part_number=s.code,description=s.description,material=s.material)),dict(command='document.metadata.set',params=dict(values=dict(part_number=s.code,description=s.description)))]
def parse_build(code):
    s=parse(code);return s,commands(s)
