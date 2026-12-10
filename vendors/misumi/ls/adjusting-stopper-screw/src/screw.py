"""Catalogue adjusting screws with accessory lock nut; Z is the screw axis."""
from dataclasses import dataclass
from pathlib import Path
from runtime.table import read_csv, num
import math
DATA=Path(__file__).resolve().parents[1]/'data'
SIZES=[{k:num(v) for k,v in r.items()} for r in read_csv(DATA/'sizes.csv')]
TYPES=read_csv(DATA/'types.csv')
ROWS={}
for t in TYPES:
    for s in SIZES:
        for length in str(s['lengths']).split('|'):
            L=int(length)
            if L==120 and t['material']=='SUS304': continue
            # The coarse M10 row extends to 100; the fine M10 row ends at 60.
            d=dict(s,L=L,pitch=s[t['pitch']],material=t['material'])
            ROWS[f"{t['type']}{s['M']}-{L}"]=d
for t in TYPES:
    if t['pitch']=='coarse':
        s=next(s for s in SIZES if s['M']==10)
        for L in (70,80,90,100): ROWS[f"{t['type']}10-{L}"]=dict(s,L=L,pitch=s['coarse'],material=t['material'])
class CodeError(ValueError): pass
@dataclass
class Screw:
    code: str
    d: dict
    @property
    def description(self): return 'MISUMI Economy adjusting stopper screw with lock nut '+self.code

def parse(code):
    c=code.strip().upper()
    if c not in ROWS: raise CodeError('Choose a listed E-ANB, E-ANBN, E-ANBS or E-ANBNS M-L combination; L120 is S45C only.')
    return Screw(c,dict(ROWS[c]))

# Tip arc: circle centred on the axis, apex exactly at z=0 (so the length is exactly L), passing 0.5M out at 0.15M.
_R=(.5**2+.15**2)/(2*.15)
TIP_MID=round(_R-math.sqrt(_R**2-.35**2),9)

def geometry(d,body='Screw'):
    c=[]
    def add(cmd,**p): c.append({'command':cmd,'params':p})
    def ex(k,f=1): return d[k]*f if isinstance(d[k],(int,float)) else f'({d[k]}) * {f}'
    add('component.create',name='Adjusting screw')
    add('sketch.create',plane={'origin':[0,0,0],'x_dir':[1,0,0],'y_dir':[0,0,1]},name='Screw section')
    add('sketch.arc.three_point',start=[0,0],through=[ex('M',.35),ex('M',TIP_MID)],end=[ex('M',.5),ex('M',.15)])
    add('sketch.line',points=[[ex('M',.5),ex('M',.15)],[ex('M',.5),d['L']],[0,d['L']],[0,0]])
    add('sketch.finish')
    add('solid.revolve',axis='y',name='Rounded tip (appearance, approximate)',body_name=body)
    # Unprinted curvature and socket depth are appearance only.
    add('sketch.create',plane={'origin':[0,0,d['L']],'x_dir':[1,0,0],'y_dir':[0,1,0]},name='Socket profile')
    add('sketch.line',points=[[ex('socket',math.cos(i*math.pi/3)/math.sqrt(3)),ex('socket',math.sin(i*math.pi/3)/math.sqrt(3))] for i in range(6)],closed=True)
    add('sketch.finish')
    add('solid.extrude',distance=ex('socket',-1),operation='cut',targets=[body],name='Socket depth (appearance, approximate)')
    add('sketch.create',plane='XY',name='Nut profile')
    add('sketch.line',points=[[ex('B',math.cos(i*math.pi/3)/math.sqrt(3)),ex('B',math.sin(i*math.pi/3)/math.sqrt(3))] for i in range(6)],closed=True)
    add('sketch.finish')
    add('solid.extrude',distance=d['T'],name='Lock nut',body_name='Lock nut')
    add('solid.cylinder',diameter=ex('M',.85),height=d['T'],axis='Z',operation='cut',targets=['Lock nut'],name='Nut pilot bore (appearance, approximate)')
    add('browser.visibility',items=['Screw section','Socket profile','Nut profile'],visible=False)
    return c

def commands(s):
    c=geometry(s.d,s.code)
    for body,r,z,length in [(s.code,s.d['M']/2,s.d['L']/2,s.d['L']),('Lock nut',s.d['M']*.85/2,s.d['T']/2,s.d['T'])]:
        c.append({'command':'solid.thread','params':{'face':[0,r,z],'designation':f"M{s.d['M']}x{s.d['pitch']:g}",'extent':'length','length':length,'name':body+' thread'}})
    c.append({'command':'component.metadata.set','params':{'component':'Adjusting screw','part_number':s.code,'description':s.description,'material':s.d['material']}})
    return c

def parse_build(code):
    s=parse(code)
    return s,commands(s)
