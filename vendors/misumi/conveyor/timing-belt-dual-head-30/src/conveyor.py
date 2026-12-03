"""Catalogue envelope model. Assembly with separately labelled approximate mechanical details."""
import re
from pathlib import Path
from dataclasses import dataclass
from runtime.table import read_csv, num
DATA=Path(__file__).resolve().parent.parent/'data'
G=[{k:num(v) if k not in ('source','page','status') else v for k,v in r.items()} for r in read_csv(DATA/'geometry.csv')]
O=read_csv(DATA/'options.csv')[0]
A={k:num(v) for k,v in read_csv(DATA/'alterations.csv')[0].items()}
class CodeError(ValueError): pass
@dataclass
class Conveyor:
    code: str
    B: int
    L: int
    belt: str
    d: dict
    power: int = 0
    specification: str = 'SCM'
    motor: str = 'G'
    reverse: int = 0
    position: int = 0
    bracket: int = 0
    @property
    def description(self):
        return self.code+'; catalogue frame and pulley envelopes; belt, drive, housings, grooves, beams, supports and hardware (appearance, approximate).'
def parse(code):
    code=code.strip().upper()
    m=re.fullmatch(O['type']+r'-(\d+)-(\d+)-(\d+)-(SCM|INV|NM)-(NH|[0-9.]+)-(H|S|D|J)-(G|J|R)(?:-(.*))?',code)
    if not m: raise CodeError('Expected type-B-L-power-specification-ratio-belt-motor; voltage fields are unsupported')
    b,l,p,s,r,belt,motor,alt=m.groups(); b,l,p=int(b),int(l),int(p)
    if b not in [int(x) for x in O['widths'].split('|')]: raise CodeError('B is not a catalogue selection')
    if not int(O['L_min'])<=l<=int(O['L_max']) or l%int(O['L_step']): raise CodeError('L must be within the catalogue range in the published increment')
    if str(p) not in O['powers'].split('|'): raise CodeError('Unsupported motor power')
    if O['type']=='E-CVGTE' and b>500 and l<=1000: raise CodeError('B above 500 requires L above 1000')
    if s=='NM':
        if r!='NH' or motor!='R': raise CodeError('NM requires NH and R')
    else:
        if r=='NH' or motor=='R': raise CodeError('Powered selection requires ratio and motor G or J')
        if s=='INV' and p==6: raise CodeError('Induction motor is unavailable at 6W')
        if s=='INV' and O['single']=='1': raise CodeError('Single track supports SCM or NM only')
        ratios=O['ratios'].split('|')
        if r not in ratios or (p==6 and float(r)<12.5): raise CodeError('Unsupported reduction ratio for this power')
    reverse=position=bracket=0
    seen=set()
    for token in alt.split('-') if alt else []:
        key='MP' if token.startswith('MP') else token
        if key in seen: raise CodeError('Duplicate alteration')
        seen.add(key)
        if token=='MK' and A['MK']==1: reverse=1
        elif token=='SCB':
            if s!='SCM': raise CodeError('SCB requires a variable speed motor')
            bracket=1
        elif re.fullmatch(r'MP[0-9]+',token) and A['MP_min']>0:
            position=int(token[2:])
            if l<A['L_min'] or not A['MP_min']<=position<=l-A['MP_end']:
                raise CodeError('MP is outside the catalogue position range')
        else: raise CodeError('Unsupported alteration for this family')
    d=next(g for g in G if g['B']==b) if O['single']=='1' else G[0]
    return Conveyor(code,b,l,belt,d,p,s,motor,reverse,position,bracket)
def commands(s, expressions=False):
    d=s.d; c=[]
    def add(cmd,**p): c.append(dict(command=cmd,params=p))
    values=dict(length=s.L,spacing=s.B,fw=d['width'],fh=d['height'],pd=d['pulley'],end=d['end'],
                drive_x=s.position or (s.L/2 if 'center' in DATA.parent.name else d['end']*2),
                side=-1 if s.reverse else 1, motor_on=int(s.specification!='NM'),
                belt_on=int(s.belt!='J'), bracket_on=s.bracket)
    if expressions:
        for k,v in values.items():
            add('parameters.add',name=k,expression=('length / 2' if k=='drive_x' and not s.position and 'center' in DATA.parent.name else str(v)),unit='mm' if k not in ('side','motor_on','belt_on','bracket_on') else '')
    length='length' if expressions else s.L
    single=O['single']=='1'
    for i in range(1 if single else 2):
        y=0 if single else (('-spacing / 2' if i==0 else 'spacing / 2') if expressions else (-1 if i==0 else 1)*s.B/2)
        # Sketch plane normal points down the conveyor X axis.
        add('sketch.create',name=f'Frame profile {i+1}',plane={'origin':[0,y,0],'x_dir':[0,1,0],'y_dir':[0,0,1]})
        w='fw' if expressions else d['width']; h='fh' if expressions else d['height']
        pts=[['-fw / 2',0],['fw / 2',0],['fw / 2','fh'],['-fw / 2','fh']] if expressions else [[-w/2,0],[w/2,0],[w/2,h],[-w/2,h]]
        add('sketch.line',points=pts,closed=True); add('sketch.finish')
        add('solid.extrude',distance=length,operation='new',name=f'Frame {i+1}',body_name=f'Frame {i+1}')
        for j in range(2):
            x=('0' if j==0 else 'length') if expressions else j*s.L
            yy=(f'({y}) - fw / 2' if expressions else y-w/2)
            add('solid.cylinder',diameter='pd' if expressions else d['pulley'],height=w,base=[x,yy,'fh / 2' if expressions else h/2],axis='Y',operation='new',name=f'Pulley {i+1}-{j+1}',body_name=f'Pulley {i+1}-{j+1}')
    # Appearance geometry uses envelope proportions, not uncited catalogue dimensions.
    def val(e):
        return e if expressions else eval(e, {'__builtins__':{}},values)
    def box(name,x,y,z,dx,dy,dz,flag=None):
        if not expressions and flag and not values[flag]: return
        name+=' (appearance, approximate)'
        add('sketch.create',name=name+' profile',plane={'origin':[val(x),val(y),val(z)],'x_dir':[1,0,0],'y_dir':[0,1,0]})
        add('sketch.line',points=[[0,0],[val(dx),0],[val(dx),val(dy)],[0,val(dy)]],closed=True)
        add('sketch.finish')
        add('solid.extrude',distance=val(dz),operation='new',name=name,body_name=name)
        if expressions and flag: add('timeline.suppress',feature=name,suppressed=not bool(values[flag]))
    for i in range(1 if single else 2):
        yy='0' if single else ('-spacing / 2' if i==0 else 'spacing / 2')
        for level in ('fh','-fh / 15'):
            box(f'Belt {i+1} {level}', '0',f'({yy}) - fw / 3',level,'length','fw * 2 / 3','fh / 15','belt_on')
        for j in range(2):
            box(f'Pulley housing {i+1}-{j+1}', '-end' if j==0 else 'length - end',f'({yy}) - fw / 2 - fw / 12','0','end * 2','fw / 12','fh')
        # Recessed side channels: their proportions are appearance only.
        for side in (-1,1):
            for level in (('fh / 4','fh / 2','fh * 3 / 4') if d['height']==49 else ('fh / 4','fh * 3 / 4')):
                name=f'Frame channel {i+1} {side} {level} (appearance, approximate)'
                add('sketch.create',name=name,plane={'origin':[val('end * 3'),val(f'({yy}) + {side} * fw / 2'),val(level)],'x_dir':[0,1,0],'y_dir':[0,0,1]})
                add('sketch.line',points=[[val('-fw / 15'),val('-fh / 30')],[val('fw / 15'),val('-fh / 30')],[val('fw / 15'),val('fh / 30')],[val('-fw / 15'),val('fh / 30')]],closed=True)
                add('sketch.finish');add('solid.extrude',distance=val('length - end * 6'),operation='cut',name=name+' cut')
    if not single:
        for i,x in enumerate(('end * 3','length - end * 3')):
            box(f'Connecting beam {i+1}',x,'-spacing / 2 + fw / 2','0','fw / 2','spacing - fw','fh / 2')
        box('Transmission shaft','drive_x','-spacing / 2','fh / 3','fw / 4','spacing','fh / 4')
    for i in range(1 if single else 2):
        yy='0' if single else ('-spacing / 2' if i==0 else 'spacing / 2')
        name=f'Belt support roller {i+1} (appearance, approximate)'
        add('solid.cylinder',diameter=val('fh / 2'),height=val('fw'),base=[val('length / 2'),val(f'({yy}) - fw / 2'),val('-fh / 3')],axis='Y',operation='new',name=name,body_name=name)
    built_in='built-in' in DATA.parent.name
    my='-fw / 2' if built_in else 'side * (spacing / 2 + fw)' if not single else 'side * fw'
    box('Drive housing','drive_x - end',my,'-fh','end * 3','fw','fh')
    box('Gearhead','drive_x',my,'-fh * 2','fw','fw','fh','motor_on')
    box('Motor','drive_x',my,'-fh * 4','fw','fw','fh * 2','motor_on')
    box('Controller bracket','drive_x',my,'-fh * 2','fw * 2','fw / 8','fh * 2','bracket_on')
    add('document.metadata.set',values={'part_number':s.code,'description':s.description})
    return c
def parse_build(code):
    s=parse(code); return s,commands(s)
