"""Catalogue envelope model. All dimensions are loaded from cited CSV rows."""
from pathlib import Path
from dataclasses import dataclass
import re
from runtime.table import read_csv,num
from .family import TYPE,SUFFIX
DATA=Path(__file__).resolve().parents[1]/'data'
TABLE={r['size']:{k:num(v) for k,v in r.items()} for r in read_csv(DATA/'dimensions.csv')}
LENGTHS=read_csv(DATA/'lengths.csv')
@dataclass
class Guide:
    code:str
    d:dict
    length:int
    holes:int
    end:float
    block_only:bool
    description:str = "MISUMI Economy catalogue envelope. Channel and flange outline (appearance, approximate)."

def parse(code):
    m=re.fullmatch(r'E-'+TYPE+r'(\d{2})'+SUFFIX+r'(B|-(\d+))',code,re.I)
    if not m:raise ValueError('Expected a catalogue set with integer length or a B single block; unsupported alterations are refused')
    if m[1] not in TABLE:raise ValueError('Size is not in this family catalogue table')
    d=TABLE[m[1]]; block=m[2].upper()=='B'; length=0 if block else int(m[3]); n=0
    if not block:
        if not d['min_length']<=length<=d['max_length']:raise ValueError('Rail length is outside the catalogue range')
        matches=[r for r in LENGTHS if r['size']==m[1] and int(r['lo'])<=length<=int(r['hi'])]
        if len(matches)!=1:raise ValueError('Rail length has no unique catalogue mounting-hole interval')
        n=int(matches[0]['holes'])
    return Guide(code,d,length,n,(length-(n-1)*d['P'])/2 if n else 0,block)

def commands(s,appearance=True):
    d=s.d; c=[]
    def add(command,**params):c.append(dict(command=command,params=params))
    add('component.create',name=s.code)
    seed=parse('E-'+TYPE+str(d['size'])+SUFFIX+'-'+str(int(d['min_length']))) if s.block_only else s
    values=dict(d);values.update(length=max(s.length,d['min_length']),holes=s.holes,end=seed.end,block_only=int(s.block_only))
    for k in ('W','B','L1','C','depth','W1','H','H2','d','D','h','P','HR','length','end'):
        add('parameters.add',name=k,expression=str(values[k]),unit='mm')
    add('parameters.add',name='holes',expression=str(max(s.holes,2)),unit='')
    add('solid.box',length='length',width='W1',height='HR',corner=[0,'-W1/2',0],operation='new',body_name='Rail',name='Rail')
    add('sketch.create',name='Rail holes',plane={'origin':[0,0,'HR'],'x_dir':[1,0,0],'y_dir':[0,1,0]})
    add('sketch.point',point=['end',0]);add('sketch.finish')
    add('solid.hole',sketch='Rail holes',diameter='d',type='counterbore',cb_diameter='D',cb_depth='h',targets=['Rail'],name='Rail bore')
    add('solid.pattern.rectangular',features=['Rail bore'],dir1=[1,0,0],spacing1='P',count1='holes',name='Rail pattern')
    add('solid.box',length='L1',width='W',height='H-H2',corner=['length/2-L1/2','-W/2','H2'],operation='new',body_name='Block',name='Block')
    add('solid.box',length='L1',width='W1',height='HR-H2',corner=['length/2-L1/2','-W1/2','H2'],operation='cut',targets=['Block'],name='Channel (appearance, approximate)')
    add('sketch.create',name='Block holes',plane={'origin':[0,0,'H'],'x_dir':[1,0,0],'y_dir':[0,1,0]})
    for dx in ([0] if d['C']==0 else [-1,1]):
        for dy in [-1,1]:add('sketch.point',point=[f'length/2+({dx})*C/2',f'({dy})*B/2'])
    add('sketch.finish')
    add('solid.hole',sketch='Block holes',thread=d['thread'],depth='depth',targets=['Block'],name='Block threads')
    if s.block_only:
        for feature in ['Rail pattern','Rail bore','Rail']:add('timeline.suppress',feature=feature,suppressed=True)
    add('browser.visibility',items=['Rail holes','Block holes'],visible=False)
    add('component.metadata.set',component=s.code,part_number=s.code,description='MISUMI Economy catalogue envelope. Channel and flange outline (appearance, approximate).',material='carbon steel')
    return c

def parse_build(code,appearance=True):
    s=parse(code)
    return s,commands(s,appearance)
