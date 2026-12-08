"""Catalogue flat belt idlers; no vendor CAD used."""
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
    def description(self): return 'MISUMI flat belt idler; crown interpolation and bearing internals (appearance, approximate)'
    @property
    def material(self): return self.row['material']
def parse(code):
    code=code.strip().upper()
    if code not in ROWS: raise CodeError('Select a printed type, diameter and width combination; unsupported widths, bores and alterations are rejected')
    return Roller(code,ROWS[code])
def geometry(v):
    D,T,L,d,P,dh,B,offset,H,F,lip=[str(v[k]) for k in ('D','T','L','d','P','dh','B','offset','H','F','lip')]
    def c(command,**params): return dict(command=command,params=params)
    # A bore through the shell leaves bearing seats at the published P diameter.
    pts=[[0,f'{dh}/2'],[0,f'{D}/2-{H}'],[f'{L}/2',f'{D}/2'],[L,f'{D}/2-{H}'],[L,f'{dh}/2']]
    cmds=[c('sketch.create',plane='XY',name='Shell profile'),c('sketch.line',points=pts,closed=True),c('sketch.finish'),c('solid.revolve',axis='x',name='Shell (appearance, approximate crown interpolation)',body_name='Shell')]
    for name,x in [('Seat left',offset),('Seat right',f'{L}-{B}')]:
        cmds.append(c('solid.cylinder',diameter=P,height=B,base=[x,0,0],axis='X',operation='cut',targets=['Shell'],name=name))
    for name,x in [('Flange left','0'),('Flange right',f'{L}-{lip}')]:
        pts=[[x,f'{P}/2'],[x,f'{D}/2+{F}'],[f'{x}+{lip}',f'{D}/2+{F}'],[f'{x}+{lip}',f'{P}/2']]
        cmds += [c('sketch.create',plane='XY',name=name+' profile'),c('sketch.line',points=pts,closed=True),c('sketch.finish'),c('solid.revolve',axis='x',operation='join',targets=['Shell'],name=name)]
    for name,x in [('Bearing left',offset),('Bearing right',f'{L}-{B}')]:
        cmds += [c('solid.cylinder',diameter=P,height=B,base=[x,0,0],axis='X',operation='new',body_name=name,name=name+' (appearance, approximate internals)'),c('solid.cylinder',diameter=d,height=B,base=[x,0,0],axis='X',operation='cut',targets=[name],name=name+' bore')]
    return cmds
def commands(s):
    raw=geometry(s.row); cmds=raw[:5]
    if s.row['count']==2: cmds+=raw[5:6]
    if s.row['F']: cmds+=raw[6:14]
    cmds+=raw[14:16]
    if s.row['count']==2: cmds+=raw[16:18]
    return [dict(command='component.create',params=dict(name=s.code))]+cmds+[dict(command='component.metadata.set',params=dict(component=s.code,part_number=s.code,description=s.description,material=s.material)),dict(command='document.metadata.set',params=dict(values=dict(part_number=s.code,description=s.description)))]
def parse_build(code):
    s=parse(code); return s,commands(s)
