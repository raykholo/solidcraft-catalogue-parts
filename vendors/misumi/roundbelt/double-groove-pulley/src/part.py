"""Catalogue pulley commands; dimensions are read from source tables."""
from dataclasses import dataclass
from pathlib import Path
from runtime.table import read_csv
from runtime.roundbelt import groove
DATA=Path(__file__).resolve().parents[1]/'data'
SIZES={r['code']:r for r in read_csv(DATA/'sizes.csv')}
APPEARANCE={r['code']:r for r in read_csv(DATA/'appearance.csv')}
MESSAGE='Unsupported catalogue pulley combination'
class CodeError(ValueError):pass
@dataclass
class Part:
    code:str
    row:dict
    @property
    def values(self):return {k:float(v) for k,v in (self.row|APPEARANCE[self.code]).items() if k not in ('code','material','surface','source','page','status')}
    @property
    def description(self):return 'MISUMI Economy pulley '+self.code

def parse(code):
    c=code.strip().upper()
    if c not in SIZES:raise CodeError(MESSAGE)
    return Part(c,SIZES[c])
def commands(p,parametric=False):
    v=p.values;out=[]
    def add(c,**kw):out.append(dict(command=c,params=kw))
    def e(s):return s if parametric else eval(s,{'__builtins__':{},'max':max},v)
    body='Pulley' if parametric else p.code
    add('component.create',name=body)
    for name,diam,height,z,op in [('Rim','D1','T','0','new')]:
        kw={'body_name':body} if op=='new' else {'targets':[body]}
        add('solid.cylinder',diameter=e(diam),height=e(height),base=[0,0,e(z)],axis='Z',operation=op,name=name,**kw)
    if parametric or v['L']>v['T']:
        add('solid.cylinder',diameter=e('D'),height=e('max(L-T,0.001)'),base=[0,0,e('T')],axis='Z',operation='join',targets=[body],name='Hub')
        if parametric:add('timeline.suppress',feature='Hub',suppressed=v['L']<=v['T'])
    add('solid.cylinder',diameter=e('bore'),height=e('L'),base=[0,0,0],axis='Z',operation='cut',targets=[body],name='Bore')
    centers=['1+R','1+R+S']
    for j,center in enumerate(centers):
        for trap in (True,False):
            if not parametric and trap!=bool(v['groove']):continue
            name=('Trapezoidal groove' if trap else 'U groove')+str(j)
            groove(add,e,body,center,trap,name)
            if parametric:
                add('timeline.suppress',feature=name,suppressed=trap!=bool(v['groove']))
                if not trap:add('timeline.suppress',feature=name+' tangents',suppressed=bool(v['groove']))
    # Two radial tap envelopes, orthogonal as in the end view.
    for axis in ('X','Y'):
        name='Tap '+axis
        if parametric or v['tap']:
            base=[0,0,e('L-ell')]
            add('solid.cylinder',diameter=e('M'),height=e('D/2'),base=base,axis=axis,operation='cut',targets=[body],name=name)
            if parametric:add('timeline.suppress',feature=name,suppressed=not bool(v['tap']))
    if parametric or v['key']:
        add('solid.box',length=e('key_width'),width=e('bore/2+key_depth'),height=e('L'),corner=[e('-key_width/2'),0,0],operation='cut',targets=[body],name='Keyway (appearance, approximate)')
        if parametric:add('timeline.suppress',feature='Keyway (appearance, approximate)',suppressed=not bool(v['key']))
    for axis in ('X','Y'):
        pos=[0,0,e('L-ell')]
        add('solid.cylinder',diameter=e('M'),height=e('D/2-bore/2'),base=[e('bore/2') if axis=='X' else 0,e('bore/2') if axis=='Y' else 0,e('L-ell')],axis=axis,operation='new',body_name='Set screw '+axis+' (appearance, approximate)',name='Set screw '+axis+' (appearance, approximate)')
    if not parametric:
        add('component.metadata.set',component=body,part_number=p.code,description=p.description,material=p.row['material'])
        add('document.metadata.set',values={'part_number':p.code,'description':p.description})
    return out

def parse_build(code):
    p=parse(code);return p,commands(p)
