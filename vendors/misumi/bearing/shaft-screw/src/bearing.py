"""Catalogue-driven nominal envelopes; internal bearing detail is appearance only."""
from pathlib import Path
from dataclasses import dataclass
from runtime.table import read_csv, num
import re
DATA = Path(__file__).resolve().parents[1] / 'data'
ROWS = {r['code']: r for r in read_csv(DATA / 'sizes.csv')}
class CodeError(ValueError): pass
@dataclass
class Part:
    code: str
    row: dict
    @property
    def description(self):
        return self.code + ': nominal catalogue geometry. Rolling elements, tracks, seals and edge breaks (appearance, approximate): omitted.'
    @property
    def material(self): return self.row['material']
def parse(code):
    key = code.strip().upper()
    if key not in ROWS:
        raise CodeError('Unsupported catalogue size, length or option: ' + code)
    return Part(key, {k:num(v) for k,v in ROWS[key].items()})
def geometry(v):
    c=[]
    def add(command, **params): c.append(dict(command=command, params=params))
    def ring(name,d,D,start,end):
        add('sketch.create',plane='XY',name=name+' profile')
        add('sketch.line',points=[[start,f'({d})/2'],[end,f'({d})/2'],[end,f'({D})/2'],[start,f'({D})/2']],closed=True)
        add('sketch.finish')
        add('solid.revolve',axis='x',name=name,body_name=name)
    if v['kind']=='screw':
        add('sketch.create',plane='XY',name='Screw profile')
        add('sketch.line',points=[[0,0],['E+L+F',0],['E+L+F','M/2'],['E+L','M/2'],['E+L','d/2'],['E','d/2'],['E','A/2'],[0,'A/2']],closed=True)
        add('sketch.finish')
        add('solid.revolve',axis='x',name='Screw',body_name='Screw')
        add('sketch.create',plane='YZ',name='Socket')
        add('sketch.line',points=[['B/sqrt(3)',0],['B/(2*sqrt(3))','B/2'],['-B/(2*sqrt(3))','B/2'],['-B/sqrt(3)',0],['-B/(2*sqrt(3))','-B/2'],['B/(2*sqrt(3))','-B/2']],closed=True)
        add('sketch.finish')
        add('solid.extrude',distance='t',operation='cut',targets=['Screw'],name='Hex socket')
    elif v['kind']=='needle':
        ring('Lower washer','d','D','0','B1')
        ring('Needle retainer (appearance, approximate)','d','D','B1','B1+B')
        ring('Upper washer','d','D','B1+B','2*B1+B')
    else: ring('Bearing envelope (appearance, approximate)','d','D','0','B')
    return c
def commands(p, parametric=False):
    dims={k:v for k,v in p.row.items() if isinstance(v,(int,float)) and k not in ('code','number')}
    c=[dict(command='parameters.add',params=dict(name=k,expression=str(v),unit='mm')) for k,v in dims.items()]
    c += [dict(command='component.create',params=dict(name=p.code))]
    c += geometry(p.row)
    c += [dict(command='component.metadata.set',params=dict(component=p.code,part_number=p.code,description=p.description,material=p.material)),dict(command='document.metadata.set',params=dict(values=dict(part_number=p.code,description=p.description)))]
    return c
def parse_build(code):
    p=parse(code)
    return p,commands(p)
