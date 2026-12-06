"""Standard-interface envelopes, not manufacturer motor replicas."""
from dataclasses import dataclass
from pathlib import Path
import re
from runtime.table import read_csv
DATA = Path(__file__).resolve().parents[1] / 'data'
ROWS = {int(r['frame']): r for r in read_csv(DATA/'frames.csv')}
LENGTHS = read_csv(DATA/'lengths.csv')
APP = {r['key']: float(r['value']) for r in read_csv(DATA/'appearance.csv')}
@dataclass
class Frame:
    code: str
    frame: int
    length: float
    option: str
    dims: dict
    @property
    def description(self):
        return f'NEMA {self.frame} mounting interface; {self.length:g} mm plain envelope; lead exit (appearance, approximate)'
def parse(code):
    # Keep the frame/length boundary explicit before removing separators.
    m = re.fullmatch(r'NEMA\s*(\d+)\s*(?:-|X|\s)\s*(\d+(?:\.\d+)?)\s*(?:MM)?\s*(?:-?\s*(DS|D|R))?', code.strip().upper())
    if not m: raise ValueError('Use NEMA17-40 or NEMA23-56, optionally -D, -R or -DS; supported frames are 17 and 23')
    frame, length, option = int(m[1]), float(m[2]), m[3] or 'R'
    if frame not in ROWS: raise ValueError('Supported NEMA frames are 17 and 23')
    d = {k: float(v) if k not in ('source','page','status') else v for k,v in ROWS[frame].items()}
    printed = [float(r['length']) for r in LENGTHS if int(r['frame']) == frame]
    d['min_l'], d['max_l'] = min(printed), max(printed)
    if not d['min_l'] <= length <= d['max_l']: raise ValueError(f'NEMA {frame} body length must be {d["min_l"]:g}..{d["max_l"]:g} mm')
    return Frame(f'NEMA{frame}-{length:g}-'+option, frame, length, option, d)
def geometry(d, L, flat=False, rear=False):
    out=[]
    def add(c, **p): out.append(dict(command=c,params=p))
    # Expressions are also used by the parametric form.
    def e(x): return str(x)
    S=e(d['square']); P=e(d['spacing']); H=e(d['pilot_h']); A=e(d['shaft_l']); L=e(L)
    C=APP['corner']
    points=[[f'-({S})/2+{C}',f'-({S})/2'],[f'({S})/2-{C}',f'-({S})/2'],[f'({S})/2',f'-({S})/2+{C}'],[f'({S})/2',f'({S})/2-{C}'],[f'({S})/2-{C}',f'({S})/2'],[f'-({S})/2+{C}',f'({S})/2'],[f'-({S})/2',f'({S})/2-{C}'],[f'-({S})/2',f'-({S})/2+{C}']]
    add('sketch.create',plane='XY',name='Corners (appearance, approximate)')
    add('sketch.line',points=points,closed=True)
    add('sketch.finish')
    add('solid.extrude',distance=f'-({L})',name='Body',body_name='Motor')
    add('solid.cylinder',diameter=d['pilot'],height=H,base=[0,0,0],axis='Z',operation='join',targets=['Motor'],name='Pilot')
    add('solid.cylinder',diameter=d['shaft'],height=A,base=[0,0,0],axis='Z',operation='join',targets=['Motor'],name='Shaft')
    if rear: add('solid.cylinder',diameter=d['shaft'],height=d['rear_l'],base=[0,0,f'-({L})-({d["rear_l"]})'],axis='Z',operation='join',targets=['Motor'],name='Rear shaft')
    if flat: add('solid.box',length=d['shaft'],width=d['shaft'],height=d['flat_l'],corner=[f'-({d["shaft"]})/2',f'({d["flat_height"]})-({d["shaft"]})/2',f'({A})-({d["flat_l"]})'],operation='cut',targets=['Motor'],name='Shaft flat')
    for x in (-1,1):
        for y in (-1,1):
            add('solid.cylinder',diameter=d['hole'],height=d['hole_depth'],base=[f'{x}*({P})/2',f'{y}*({P})/2',f'-({d["hole_depth"]})'],axis='Z',operation='cut',targets=['Motor'],name=f'Mounting hole {x} {y}')
    add('solid.box',length=APP['lead_width'],width=APP['lead_depth'],height=APP['lead_height'],corner=[-APP['lead_width']/2,f'({S})/2-({APP["lead_depth"]})/2',f'-({L})'],operation='join',targets=['Motor'],name='Lead exit (appearance, approximate)')
    return out
def parse_build(code):
    s=parse(code)
    cmds=[dict(command='component.create',params=dict(name=s.code))]+geometry(s.dims,s.length,s.option=='D',s.option=='DS')
    cmds.append(dict(command='component.metadata.set',params=dict(component=s.code,part_number=s.code,description=s.description,material='Unspecified')))
    return s,cmds
