"""Catalogue clamp pulley, turned about Z; dimensions come only from CSV."""
from dataclasses import dataclass
from pathlib import Path
import math
from runtime.table import read_csv
DATA=Path(__file__).resolve().parents[1]/'data'
SIZES={r['code']:r for r in read_csv(DATA/'sizes.csv')}
APPEARANCE={r['name']:float(r['value']) for r in read_csv(DATA/'appearance.csv')}
MESSAGE='Unsupported catalogue clamp pulley combination; choose a listed type, pitch diameter, groove radius and bore'
class CodeError(ValueError):pass
@dataclass
class Part:
    code:str
    row:dict
    @property
    def values(self):return {k:float(self.row[k]) for k in ('pd','R','bore','D','D1','D2','h','W','L','T','ell','X','M','d1','d2','groove')}
    @property
    def description(self):return 'MISUMI Economy clamp pulley '+self.code+'; nominal H8 bore before slitting; accessory finish (appearance, approximate)'
def parse(code):
    c=code.strip().upper()
    if c not in SIZES:raise CodeError(MESSAGE)
    return Part(c,SIZES[c])
def commands(p,parametric=False):
    v=p.values;v.update(APPEARANCE);out=[]
    def add(c,**kw):out.append(dict(command=c,params=kw))
    def e(s):return s if parametric else eval(s,{'__builtins__':{}},v)
    body='Pulley' if parametric else p.code
    add('component.create',name=body)
    def cyl(name,d,h,z,operation):
        kw=dict(diameter=e(d),height=e(h),base=[0,0,e(z)],axis='Z',operation=operation,name=name)
        kw.update(dict(body_name=body) if operation=='new' else dict(targets=[body]));add('solid.cylinder',**kw)
    cyl('Rim','D1','T','0','new');cyl('Clamp hub','D','L-T','T','join');cyl('H8 bore','bore','L','0','cut')
    # Two alternative cut profiles share the same turned blank.
    for trap in (True,False):
        if not parametric and trap!=bool(v['groove']):continue
        name='Trapezoidal groove' if trap else 'U groove'
        from runtime.roundbelt import groove
        groove(add,e,body,'T/2',trap,name)
        if parametric and not trap:add('timeline.suppress',feature=name+' tangents',suppressed=bool(v['groove']))
        if parametric:add('timeline.suppress',feature=name,suppressed=trap!=bool(v['groove']))
    add('solid.box',length=e('D'),width=e('slit'),height=e('L-T'),corner=[e('-D/2'),e('-slit/2'),e('T')],operation='cut',targets=[body],name='Clamp split')
    for sign in (-1,1):
        # Counterbore floor depth is not specified by the catalogue.
        add('solid.cylinder',diameter=e('d2'),height=e('D/2-slit/2'),base=[e(f'{sign}*X'),e('slit/2'),e('L-ell')],axis='Y',operation='cut',targets=[body],name=f'Clamp through hole {sign}')
        add('solid.cylinder',diameter=e('d1'),height=e('counterbore_depth'),base=[e(f'{sign}*X'),e('D/2-counterbore_depth'),e('L-ell')],axis='Y',operation='cut',targets=[body],name=f'Counterbore {sign} (appearance, approximate)')
        add('solid.cylinder',diameter=e('M'),height=e('D/2-slit/2'),base=[e(f'{sign}*X'),e('-D/2'),e('L-ell')],axis='Y',operation='cut',targets=[body],name=f'Clamp tap {sign}')
        # Nominal thread envelope; the unprinted pilot diameter is not certified.
        add('solid.thread',face=[sign*v['X']+v['M']/2,-v['D']/4,v['L']-v['ell']],designation='M'+str(int(v['M'])),extent='length',length=e('D/2-slit/2'),name=f'Clamp thread {sign}')
    for sign in (-1,1):
        add('solid.cylinder',diameter=e('M*screw_shank_ratio'),height=e('D*screw_length_ratio'),base=[e(f'{sign}*X'),e('-D*screw_start_ratio'),e('L-ell')],axis='Y',operation='new',body_name=f'Clamp screw {sign} (appearance, approximate)',name=f'Clamp screw shank {sign} (appearance, approximate)')
        add('solid.cylinder',diameter=e('d1*screw_head_ratio'),height=e('counterbore_depth'),base=[e(f'{sign}*X'),e('D/2-counterbore_depth'),e('L-ell')],axis='Y',operation='join',targets=[f'Clamp screw {sign} (appearance, approximate)'],name=f'Clamp screw head {sign} (appearance, approximate)')
    if not parametric:
        add('component.metadata.set',component=body,part_number=p.code,description=p.description,material=p.row['material'])
        add('document.metadata.set',values={'part_number':p.code,'description':p.description})
    return out
def parse_build(code):
    p=parse(code);return p,commands(p)
