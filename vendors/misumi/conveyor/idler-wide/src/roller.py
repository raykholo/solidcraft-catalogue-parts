"""Published idler ordering ranges; no vendor CAD."""
from dataclasses import dataclass
from pathlib import Path
import re
from runtime.table import read_csv,num
class CodeError(ValueError): pass
ROWS={r['key']:{k:num(v) for k,v in r.items()} for r in read_csv(Path(__file__).resolve().parents[1]/'data/sizes.csv')}
@dataclass
class Roller:
    code: str
    row: dict
    @property
    def description(self): return 'MISUMI flat belt idler; crown interpolation, bearing internals and flange fasteners (appearance, approximate)'
    @property
    def material(self): return self.row['material']
def parse(code):
    code=code.strip().upper()
    m=re.fullmatch(r'(E-ROF[A-Z]+\d+-\d+A?)-L(\d+)(?:-H(\d+(?:\.\d+)?))?(?:-X(\d+(?:\.\d+)?)-Y(\d+(?:\.\d+)?)-Z(\d+(?:\.\d+)?))?',code)
    if not m or m[1] not in ROWS: raise CodeError('Select a published type, diameter and bore; alterations are unsupported')
    v=dict(ROWS[m[1]]);v['L']=int(m[2]);v.update(H=0,X=7,Y=5,Z=2)
    if not v['Lmin']<=v['L']<=v['Lmax'] or v['L']<2*v['B']+2: raise CodeError('L must be in the catalogue range, in 1 mm increments, and at least 2B+2')
    if (m[3] is not None)!=(v['mode']=='crown') or (m[4] is not None)!=(v['mode']=='groove'): raise CodeError('H is required only for crowns; X/Y/Z are required only for grooves')
    if m[3]:
        v['H']=float(m[3])
        if v['H'] not in (v['Hmin'],v['Hmid'],v['Hmax']): raise CodeError('Select a published crown H')
    if m[4]:
        for k,value in zip(('X','Y','Z'),m.group(4,5,6)):
            value=float(value)
            if not v[k+'min']<=value<=v[k+'max'] or abs(value*10-round(value*10))>1e-7: raise CodeError(k+' must be in the catalogue range in 0.1 mm increments')
            v[k]=value
    return Roller(code,v)
def geometry(v):
    D,d,L,d1,D1,B,H,F,lip,X,Y,Z=[str(v[k]) for k in ('D','d','L','d1','D1','B','H','F','lip','X','Y','Z')]
    def c(command,**params): return dict(command=command,params=params)
    pts=[[0,f'{D1}/2'],[0,f'{D}/2'],[f'{L}/2',f'{D}/2+{H}'],[L,f'{D}/2'],[L,f'{D1}/2'],[f'{L}-{B}',f'{D1}/2'],[f'{L}-{B}',f'{d1}/2'],[B,f'{d1}/2'],[B,f'{D1}/2']]
    cmds=[c('sketch.create',plane='XY',name='Shell profile'),c('sketch.line',points=pts,closed=True),c('sketch.finish'),c('solid.revolve',axis='x',name='Shell (appearance, approximate crown interpolation)',body_name='Shell')]
    # A trapezoid with the catalogue top width X, bottom width Y and radial depth Z.
    pts=[[f'({L}-{X})/2',f'{D}/2'],[f'({L}+{X})/2',f'{D}/2'],[f'({L}+{Y})/2',f'{D}/2-{Z}'],[f'({L}-{Y})/2',f'{D}/2-{Z}']]
    cmds += [c('sketch.create',plane='XY',name='Groove profile'),c('sketch.line',points=pts,closed=True),c('sketch.finish'),c('solid.revolve',axis='x',operation='cut',targets=['Shell'],name='Groove')]
    for name,x in [('Flange left',f'-{lip}'),('Flange right',L)]:
        pts=[[x,f'{D1}/2'],[x,f'{F}/2'],[f'{x}+{lip}',f'{F}/2'],[f'{x}+{lip}',f'{D1}/2']]
        cmds += [c('sketch.create',plane='XY',name=name+' profile'),c('sketch.line',points=pts,closed=True),c('sketch.finish'),c('solid.revolve',axis='x',operation='join',targets=['Shell'],name=name)]
    for name,x in [('Bearing left','0'),('Bearing right',f'{L}-{B}')]:
        cmds += [c('solid.cylinder',diameter=D1,height=B,base=[x,0,0],axis='X',operation='new',body_name=name,name=name+' (appearance, approximate internals)'),c('solid.cylinder',diameter=d,height=B,base=[x,0,0],axis='X',operation='cut',targets=[name],name=name+' bore')]
    return cmds
def commands(s):
    raw=geometry(s.row);cmds=raw[:4]
    if s.row['mode']=='groove':cmds+=raw[4:8]
    if s.row['mode']=='flange':cmds+=raw[8:16]
    cmds+=raw[16:]
    return [dict(command='component.create',params=dict(name=s.code))]+cmds+[dict(command='component.metadata.set',params=dict(component=s.code,part_number=s.code,description=s.description,material=s.material)),dict(command='document.metadata.set',params=dict(values=dict(part_number=s.code,description=s.description)))]
def parse_build(code):
    s=parse(code);return s,commands(s)
