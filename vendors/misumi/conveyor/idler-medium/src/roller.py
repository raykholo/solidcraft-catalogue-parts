"""Catalogue medium idlers; bearing internals are appearance, approximate."""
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
        return 'MISUMI medium flat belt idler; nominal catalogue dimensions; crown interpolation (appearance, approximate)'
    @property
    def material(self): return 'Aluminum alloy, clear anodized; bearings'
def parse(code):
    code=code.strip().upper()
    if code not in ROWS: raise CodeError('Select a catalogue type, diameter, bore and width combination; crown requires H0.8; alterations are unsupported')
    return Roller(code,ROWS[code])
def geometry(v):
    D,d,L,d1,D1,B,H=[str(v[k]) for k in ('D','d','L','d1','D1','B','H')]
    def c(command,**params): return dict(command=command,params=params)
    # Straight-line crown interpolation is explicitly appearance; endpoints and H are printed.
    pts=[[0,f'{D1}/2'],[0,f'{D}/2-{H}'],[f'{L}/2',f'{D}/2'],[L,f'{D}/2-{H}'],[L,f'{D1}/2'],[f'{L}-{B}',f'{D1}/2'],[f'{L}-{B}',f'{d1}/2'],[B,f'{d1}/2'],[B,f'{D1}/2']]
    cmds=[c('sketch.create',plane='XY',name='Shell profile'),c('sketch.line',points=pts,closed=True),c('sketch.finish'),c('solid.revolve',axis='x',name='Shell (appearance, approximate crown)',body_name='Shell')]
    for name,x in [('Bearing left','0'),('Bearing right',f'{L}-{B}')]:
        cmds += [c('solid.cylinder',diameter=D1,height=B,base=[x,0,0],axis='X',operation='new',body_name=name,name=name+' (appearance, approximate internals)'),c('solid.cylinder',diameter=d,height=B,base=[x,0,0],axis='X',operation='cut',targets=[name],name=name+' bore')]
    return cmds
def commands(s):
    return [dict(command='component.create',params=dict(name=s.code))]+geometry(s.row)+[dict(command='component.metadata.set',params=dict(component=s.code,part_number=s.code,description=s.description,material=s.material)),dict(command='document.metadata.set',params=dict(values=dict(part_number=s.code,description=s.description)))]
def parse_build(code):
    s=parse(code)
    return s,commands(s)
