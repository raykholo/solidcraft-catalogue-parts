"""Catalogue-backed locating bushing parser and SolidCraft command builder."""
import json,re,math
from pathlib import Path
from dataclasses import dataclass
from runtime.table import read_csv,num
DATA=Path(__file__).resolve().parents[1]/'data'
CFG=json.loads(Path(__file__).with_name('config.json').read_text())
TYPES={r['type']:r for r in read_csv(DATA/'types.csv')}
ROWS=[{k:num(v) for k,v in r.items()} for r in read_csv(DATA/'sizes.csv')]
class CodeError(ValueError): pass
@dataclass
class Part:
 code:str
 type:str
 r:dict
 P:float
 L:float
 W:float=0
 @property
 def material(self):return TYPES[self.type]['material']+'; '+TYPES[self.type]['surface']
 @property
 def description(self):return f'{self.code}: nominal catalogue dimensions ({self.r["source"]} {self.r["page"]}); {self.material}. Chamfers, relief and adhesive grooves (appearance, approximate): omitted.'
def parse(code):
 s=code.strip().upper()
 if CFG['fixed']:
  m=re.fullmatch(r'(.+?)(\d+)-(\d+)',s)
 else:m=re.fullmatch(r'(.+?)(\d+)-P(\d+(?:\.\d+)?)-'+(r'W(\d+(?:\.\d+)?)-' if CFG['slot'] else '')+r'L(\d+(?:\.\d+)?)',s)
 if not m or m[1] not in TYPES:raise CodeError('Unsupported type, option or ordering syntax; use a catalogue code without alterations')
 typ=m[1];d=float(m[2]);P=d if CFG['fixed'] else float(m[3]);L=float(m.groups()[-1]);W=float(m[4]) if CFG['slot'] else 0
 r=next((r for r in ROWS if (r['pmin'] if CFG['fixed'] else r['D'])==d),None)
 if r is None:raise CodeError('Unsupported catalogue size')
 def step(v,s):return abs(v/s-round(v/s))<1e-7
 if not r['pmin']<=P<=r['pmax'] or not step(P,r['pstep']):raise CodeError('P is outside the printed range or increment')
 if not r['lmin']<=L<=r['lmax'] or not step(L,r['lstep']):raise CodeError('L is outside the printed range or increment')
 if CFG['fixed']:
  if L not in [float(x) for x in str(r['lengths']).split()]:raise CodeError('Length is not a catalogue selection')
 else:
  if L+r['T']>P*(r['ratio_small'] if P<=r['ratio_break'] else r['ratio_large'])+1e-8:raise CodeError('L plus T exceeds the catalogue bore-dependent length limit')
 if CFG['slot'] and (not r['wmin']<=W<P or not step(W,r['wstep'])):raise CodeError('W must satisfy the printed minimum, W < P and increment')
 return Part(s,typ,r,P,L,W)
def commands(b,parametric=False):
 c=[]
 def add(command,**params):c.append(dict(command=command,params=params))
 def v(key):return key if parametric else dict(b.r,P=b.P,L=b.L,W=b.W)[key]
 def expr(e,value):return e if parametric else value
 D,H,T,P,L,W=[v(k) for k in ['D','H','T','P','L','W']]
 add('component.create',name=b.code)
 # Every shouldered row has T > 0. Barrel extends from T to T+L.
 add('sketch.create',plane='XY',name='Profile')
 length=expr('L + T',b.L+b.r['T']);R=expr('D / 2',b.r['D']/2)
 pts=[[0,0],[length,0],[length,R]]
 if b.r['T'] and CFG['shape']=='round':pts += [[T,R],[T,expr('H / 2',b.r['H']/2)],[0,expr('H / 2',b.r['H']/2)]]
 else:pts += [[0,R]]
 if CFG['fixed'] and b.r['outer_chamfer']:
  chamfer=b.r['outer_chamfer'];rh=b.r['H']/2
  pts=pts[:-1]+[[v('outer_chamfer'),expr('H/2',rh)],[0,expr('H/2-outer_chamfer',rh-chamfer)]]
 add('sketch.line',points=pts,closed=True);add('sketch.finish');add('solid.revolve',axis='x',name='Body',body_name=b.code)
 if b.r['T'] and CFG['shape']=='compact':
  e=b.r['B']/2;q=math.sqrt((b.r['H']/2)**2-e**2)
  E=expr('B / 2',e);Q=expr('sqrt(H*H/4-B*B/4)',q)
  negE=expr('-B / 2',-e);negQ=expr('-sqrt(H*H/4-B*B/4)',-q)
  add('sketch.create',plane='YZ',name='Flange')
  add('sketch.line',points=[[E,negQ],[E,Q]])
  add('sketch.arc.three_point',start=[E,Q],through=[0,expr('H / 2',b.r['H']/2)],end=[negE,Q])
  add('sketch.line',points=[[negE,Q],[negE,negQ]])
  add('sketch.arc.three_point',start=[negE,negQ],through=[0,expr('-H / 2',-b.r['H']/2)],end=[E,negQ]);add('sketch.finish');add('solid.extrude',distance=T,operation='join',targets=[b.code],name='Flange body')
 add('sketch.create',plane='YZ',name='Bore profile')
 if CFG['slot']:
  w=b.W/2;z=(b.P-b.W)/2
  X=expr('W / 2',w);NX=expr('-W / 2',-w);Z=expr('(P-W)/2',z);NZ=expr('-(P-W)/2',-z)
  add('sketch.line',points=[[X,NZ],[X,Z]])
  add('sketch.arc.three_point',start=[X,Z],through=[0,expr('P / 2',b.P/2)],end=[NX,Z])
  add('sketch.line',points=[[NX,Z],[NX,NZ]])
  add('sketch.arc.three_point',start=[NX,NZ],through=[0,expr('-P / 2',-b.P/2)],end=[X,NZ])
 else:add('sketch.circle.center',center=[0,0],diameter=expr('P',b.P))
 add('sketch.finish');add('solid.extrude',distance=length,operation='cut',targets=[b.code],name='Bore')
 if CFG['fixed']:
  er=b.r['entry_radius'];p=b.P/2
  add('sketch.create',plane='XY',name='Bore entry radius profile')
  start=[v('entry_radius'),expr('P/2',p)]
  end=[0,expr('P/2+entry_radius',p+er)]
  add('sketch.line',points=[[0,expr('P/2',p)],start])
  add('sketch.arc.three_point',start=start,through=[expr('entry_radius-entry_radius/sqrt(2)',er-er/math.sqrt(2)),expr('P/2+entry_radius-entry_radius/sqrt(2)',p+er-er/math.sqrt(2))],end=end)
  add('sketch.line',points=[end,[0,expr('P/2',p)]])
  add('sketch.finish');add('solid.revolve',axis='x',operation='cut',targets=[b.code],name='Bore entry radius')
 if CFG['groove']:
  mid=b.r['T']+b.L/2
  half=b.r['groove_width']/2; depth=b.r['groove_depth']
  add('sketch.create',plane='XY',name='Fixing groove profile')
  add('sketch.line',points=[[expr('T+L/2-groove_width/2',mid-half),expr('D/2-groove_depth',b.r['D']/2-depth)],[expr('T+L/2+groove_width/2',mid+half),expr('D/2-groove_depth',b.r['D']/2-depth)],[expr('T+L/2+groove_width/2',mid+half),R],[expr('T+L/2-groove_width/2',mid-half),R]],closed=True)
  add('sketch.finish');add('solid.revolve',axis='x',operation='cut',targets=[b.code],name='Fixing groove')
 for i in range(int(b.r['n'])):
  if CFG['shape']=='compact':a=math.pi/2+i*math.pi
  else:a=math.pi/2+i*2*math.pi/b.r['n']
  y,z=math.cos(a)/2,math.sin(a)/2
  add('solid.cylinder',diameter=v('hd'),height=T,base=[0,expr(f'A*({y})',b.r['A']*y),expr(f'A*({z})',b.r['A']*z)],axis='X',operation='cut',targets=[b.code],name=f'Mounting hole {i+1}')
  if b.r['cb']:
   add('solid.cylinder',diameter=v('cb'),height=v('dep'),base=[expr('T-dep',b.r['T']-b.r['dep']),expr(f'A*({y})',b.r['A']*y),expr(f'A*({z})',b.r['A']*z)],axis='X',operation='cut',targets=[b.code],name=f'Counterbore {i+1}')
 if CFG['slot'] and not b.r['n']:
  add('solid.cylinder',diameter=v('notch_diameter'),height=T,base=[0,expr('H/2',b.r['H']/2),0],axis='X',operation='cut',targets=[b.code],name='Flange fixing notch')
 add('component.metadata.set',component=b.code,part_number=b.code,description=b.description,material=b.material)
 add('document.metadata.set',values={'part_number':b.code,'description':b.description})
 return c
def parse_build(code):
 b=parse(code);return b,commands(b)
