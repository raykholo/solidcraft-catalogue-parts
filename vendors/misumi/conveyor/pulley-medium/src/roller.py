"""Catalogue medium pulleys; crown interpolation is appearance, approximate."""
from dataclasses import dataclass
from pathlib import Path
from runtime.table import read_csv, num
class CodeError(ValueError):
    pass
ROWS = {r['key']: {k:num(v) for k,v in r.items()} for r in read_csv(Path(__file__).resolve().parents[1]/'data/sizes.csv')}
@dataclass
class Roller:
    code: str
    row: dict
    @property
    def description(self):
        return 'MISUMI medium flat belt pulley; nominal catalogue dimensions; crown interpolation (appearance, approximate)'
    @property
    def material(self): return 'Aluminum alloy, clear anodized'
def parse(code):
    code=code.strip().upper()
    if code not in ROWS: raise CodeError('Select a catalogue type, diameter, bore and width combination; only N keyway bores are offered; alterations are unsupported')
    return Roller(code,ROWS[code])
def geometry(v, threads=True):
    from math import sin,cos,pi
    D,d,L,H,K,M,ell,b,t=[str(v[k]) for k in ('D','d','L','H','K','M','ell','b','t')]
    def c(command,**params): return dict(command=command,params=params)
    pts=[[0,f'{d}/2'],[0,f'{D}/2-{H}'],[f'{L}/2',f'{D}/2'],[L,f'{D}/2-{H}'],[L,f'{d}/2']]
    cmds=[c('sketch.create',plane='XY',name='Profile'),c('sketch.line',points=pts,closed=True),c('sketch.finish'),c('solid.revolve',axis='x',name='Crown (appearance, approximate interpolation)',body_name='Pulley')]
    # Full-length keyway with the central relief shown in the drawing.
    for name,start,length,width in [('Keyway','0',L,b),('Key relief',f'({L}-{K})/2',K,f'{b}+1')]:
        plane=dict(origin=[start,0,0],x_dir=[0,1,0],y_dir=[0,0,1])
        pts=[[f'-({width})/2',0],[f'({width})/2',0],[f'({width})/2',f'{d}/2+{t}'],[f'-({width})/2',f'{d}/2+{t}']]
        cmds += [c('sketch.create',plane=plane,name=name),c('sketch.line',points=pts,closed=True),c('sketch.finish'),c('solid.extrude',distance=length,operation='cut',targets=['Pulley'],name=name)]
    if not threads: return cmds
    for side,x in [('left',ell),('right',f'{L}-{ell}')]:
        for i,angle in enumerate([0,120]):
            y,z=cos(angle*pi/180),sin(angle*pi/180)
            # S1 11-080: H is radial; the hole station is ell from the end.
            radius=f'{D}/2-{H}+2*{H}*{ell}/{L}'
            cmds.append(c('solid.hole',position=[x,f'({radius})*{y}',f'({radius})*{z}'],direction=[0,-y,-z],thread='M'+M,depth=f'({radius})-{d}/2',targets=['Pulley'],name=f'Tapped {side} {i}'))
    return cmds
def commands(s):
    return [dict(command='component.create',params=dict(name=s.code))]+geometry(s.row)+[dict(command='component.metadata.set',params=dict(component=s.code,part_number=s.code,description=s.description,material=s.material)),dict(command='document.metadata.set',params=dict(values=dict(part_number=s.code,description=s.description)))]
def parse_build(code):
    s=parse(code)
    return s,commands(s)
