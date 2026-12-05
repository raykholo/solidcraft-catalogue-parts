"""Catalogue round-belt idler; dimensions are read exclusively from tables."""
from dataclasses import dataclass
from pathlib import Path
import re, math
from runtime.table import read_csv,num
DATA=Path(__file__).resolve().parents[1]/'data'
ROWS=[{k:num(v) for k,v in r.items()} for r in read_csv(DATA/'sizes.csv')]
WIDE='wide' in str(DATA)
PREFIX='MBG' if WIDE else 'MBF'
MESSAGE='Unsupported idler code, PD/R combination or option; starred rows are standard only. Bolt and nut additions are not specified.'
@dataclass
class Part:
 code:str
 row:dict
 threaded:bool
 material:str
 @property
 def description(self):
  return f'MISUMI {self.code}; bearing {self.row["bearing"]}; nominal catalogue dimensions {self.row}. Bearing internals, retaining rings, swage, thread helices, shoulder diameter, wrench socket and finishes (appearance, approximate).'
def parse(code):
 s=code.strip().upper()
 m=re.fullmatch(r'E-'+PREFIX+r'(N[MAS]?|[MAS]?)(\d+)-(\d+(?:\.\d+)?)',s)
 if not m:raise ValueError(MESSAGE)
 suffix,pd,r=m.groups(); threaded=suffix.startswith('N')
 row=next((x for x in ROWS if x['PD']==float(pd) and x['R']==float(r)),None)
 if row is None or (threaded and row['standard_only']):raise ValueError(MESSAGE)
 material='Aluminum alloy' if suffix.endswith('A') else 'Stainless steel' if suffix.endswith('S') else 'General structural steel or carbon steel'
 return Part(s,row,threaded,material)
def values(p):
 r=p.row
 L=r['T'] if WIDE else r['B']
 vals={k:float(v) for k,v in r.items() if isinstance(v,(float,int))}
 # p.731 (07-092): the wide bearing sits against the floor of the P seat at
 # depth t. p.732 (07-093): the narrow bearing fills the width B.
 start=r['t']-r['B'] if WIDE else 0.0
 vals.update(L=L,bearing_start=start,bearing_end=start+r['B'],bore=r['dh'] if WIDE else r['P'])
 # The shoulder is wider than the pin in both drawings but has no published
 # diameter (appearance, approximate); only its length F1 is a catalogue value.
 vals.update(shoulder_d=r['d']+(r['P']-r['d'])/4)
 # Wide profile has 60 degree tangent flanks and a circular root.
 R=r['R']; root=r['D1']/2
 vals.update(a=L/2-R*math.cos(math.pi/6),b=L/2+R*math.cos(math.pi/6),root=root,join=root+R/2,outer=r['D']/2,center=L/2)
 if not WIDE:
  vals.update(a=L/2-R,b=L/2+R,join=root+R)
 # Catalogue p.731: tangent flanks; p.732: vertical lips at the semicircle ends.
 spread=(vals['outer']-vals['join'])*math.tan(math.radians(r['angle']/2)) if WIDE else 0
 vals.update(left=vals['a']-spread,right=vals['b']+spread)
 return vals
def geometry(p,expression=False):
 v=values(p);cmds=[]
 def add(c,**kw):cmds.append(dict(command=c,params=kw))
 def x(k):return k if expression else v[k]
 def pt(a,b):return [x(a),x(b)]
 add('component.create',name='Idler')
 add('sketch.create',plane='XY',name='Groove profile')
 # Bearing seat is open through the pulley; the bearing is a separate annulus.
 if WIDE:
  pts=[[0,x('bore')/2 if not expression else 'bore / 2'],[x('L'),x('bore')/2 if not expression else 'bore / 2'],[x('L'),x('outer')],pt('right','outer'),pt('b','join')]
  end=[0,x('outer')]
 else:
  # Full semicircular narrow groove with the published 0.1 mm rim.
  v['a']=v['L']/2-v['R'];v['b']=v['L']/2+v['R'];v['join']=v['root']+v['R']
  pts=[[0,x('bore')/2 if not expression else 'bore / 2'],[x('L'),x('bore')/2 if not expression else 'bore / 2'],[x('L'),x('outer')],pt('right','outer'),pt('b','join')];end=[0,x('outer')]
 add('sketch.line',points=pts)
 add('sketch.arc.three_point',start=pt('b','join'),through=pt('center','root'),end=pt('a','join'))
 add('sketch.line',points=[pt('a','join'),pt('left','outer'),end,pts[0]])
 add('sketch.finish');add('solid.revolve',axis='x',name='Pulley',body_name='Pulley')
 def ring(name,od,id,start,length):
  add('solid.cylinder',diameter=od,height=length,axis='X',base=[start,0,0],name=name,body_name=name)
  add('solid.cylinder',diameter=id,height=length,axis='X',base=[start,0,0],operation='cut',targets=[name],name=name+' bore')
 ring('Bearing envelope',x('P'),x('d'),x('bearing_start'),x('B'))
 if WIDE:
  # Counterbored bearing relief dh extends from t to the far face.
  add('solid.cylinder',diameter=x('P'),height=x('t'),axis='X',base=[0,0,0],operation='cut',targets=['Pulley'],name='Bearing relief')
 if p.threaded:
  add('solid.cylinder',diameter=x('d'),height=x('L'),axis='X',name='Swaged shaft envelope',body_name='Shaft')
  add('solid.cylinder',diameter=x('shoulder_d'),height=x('F1'),axis='X',base=[x('L'),0,0],operation='join',targets=['Shaft'],name='Shoulder')
  add('solid.cylinder',diameter=x('M'),height=x('F'),axis='X',base=['L + F1' if expression else v['L']+v['F1'],0,0],operation='join',targets=['Shaft'],name='Male thread envelope')
 return cmds
def parse_build(code):
 p=parse(code);cmds=geometry(p)
 cmds += [dict(command='component.metadata.set',params=dict(component='Idler',part_number=p.code,description=p.description,material=p.material)),dict(command='document.metadata.set',params=dict(values=dict(part_number=p.code,description=p.description)))]
 return p,cmds
