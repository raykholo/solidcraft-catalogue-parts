"""MISUMI polyurethane pushers, using only the published size table."""
import json,re,math
from pathlib import Path
from dataclasses import dataclass
from runtime.table import read_csv,num
DATA=Path(__file__).resolve().parents[1]/'data'
CFG=json.loads(Path(__file__).with_name('config.json').read_text())
TYPES={r['type']:r for r in read_csv(DATA/'types.csv')}
ROWS={r['size']:{k:num(v) for k,v in r.items()} for r in read_csv(DATA/'sizes.csv')}
class CodeError(ValueError):pass
@dataclass
class Part:
    code:str
    type:str
    r:dict
    @property
    def material(self):return TYPES[self.type]['material']+'; SUS304 equivalent core'
    @property
    def description(self):
        return (f'{self.code}; {self.material}; M{self.r["M"]:g}x{self.r["pitch"]:g}; '
                f'core axial dimension l1 {self.r["l1"]:g} mm; flats l2 {self.r["l2"]:g} mm; '
                'nominal dimensions; internal core, thread helix and stud end chamfers (appearance, approximate): not represented')
def parse(code):
    s=code.strip().upper();m=re.fullmatch(r'(.+?)(\d+A?)',s)
    if not m or m[1] not in TYPES:raise CodeError('Unsupported type, option or ordering syntax; use a catalogue code without alterations')
    if m[2] not in ROWS:raise CodeError('Unsupported catalogue size')
    return Part(s,m[1],ROWS[m[2]])
def commands(b,parametric=False):
    c=[]
    def add(command,**params):c.append(dict(command=command,params=params))
    def v(k):return k if parametric else b.r[k]
    def ex(e,n):return e if parametric else n
    add('component.create',name=b.code)
    add('sketch.create',plane='XY',name='Profile')
    radius=b.r['D']/2;L=b.r['L'];S=b.r['SR'];edge=b.r['R']
    if int(TYPES[b.type]['round']):
        sag=S-math.sqrt(S*S-radius*radius)
        add('sketch.line',points=[[0,0],[v('L'),0],[v('L'),ex('D/2',radius)],[ex('SR-sqrt(SR*SR-D*D/4)',sag),ex('D/2',radius)]])
        add('sketch.arc.three_point',start=[ex('SR-sqrt(SR*SR-D*D/4)',sag),ex('D/2',radius)],through=[ex('SR-sqrt(SR*SR-D*D/16)',S-math.sqrt(S*S-radius*radius/4)),ex('D/4',radius/2)],end=[0,0])
    else:
        add('sketch.line',points=[[0,0],[v('L'),0],[v('L'),ex('D/2',radius)],[v('R'),ex('D/2',radius)]])
        add('sketch.arc.three_point',start=[v('R'),ex('D/2',radius)],through=[ex('R-R/sqrt(2)',edge-edge/math.sqrt(2)),ex('D/2-R+R/sqrt(2)',radius-edge+edge/math.sqrt(2))],end=[0,ex('D/2-R',radius-edge)])
        add('sketch.line',points=[[0,ex('D/2-R',radius-edge)],[0,0]])
    add('sketch.finish');add('solid.revolve',axis='x',name='Body',body_name=b.code)
    # Two opposing wrench flats occupy the printed l2 length at the mounting end.
    for sign in (1,-1):
        add('sketch.create',plane={'origin':[0,0,ex('-D',-b.r['D'])],'x_dir':[1,0,0],'y_dir':[0,1,0]},name=f'Flat profile {sign}')
        y=ex(f'{sign}*W/2',sign*b.r['W']/2);outside=ex(f'{sign}*D',sign*b.r['D'])
        x=ex('L-l2',L-b.r['l2'])
        add('sketch.line',points=[[x,y],[v('L'),y],[v('L'),outside],[x,outside]],closed=True)
        add('sketch.finish');add('solid.extrude',distance=ex('2*D',2*b.r['D']),operation='cut',targets=[b.code],name=f'Wrench flat {sign}')
    if CFG['threaded']:
        add('solid.cylinder',diameter=v('M'),height=v('stud_length'),base=[v('L'),0,0],axis='X',operation='join',targets=[b.code],name='Nominal threaded stud')
    else:
        add('solid.cylinder',diameter=v('M'),height=v('depth'),base=[ex('L-depth',L-b.r['depth']),0,0],axis='X',operation='cut',targets=[b.code],name='Nominal tapped bore')
    add('component.metadata.set',component=b.code,part_number=b.code,description=b.description,material=b.material)
    add('document.metadata.set',values={'part_number':b.code,'description':b.description})
    return c
def parse_build(code):
    b=parse(code);return b,commands(b)
