"""Expression-driven transverse involute spaces on the published cone envelope."""
import math
from runtime.table import read_csv,num
from .bevel import DATA,SIZES
PROFILE={r['name']:num(r['value']) for r in read_csv(DATA/'profile.csv')}

def values(s):
 return {k:s.row[k] for k in ('module','teeth','L','G','D','H','S','l2','M')} | dict(bore=s.bore,tapped=int(s.tapped))

def geometry(v,body,all_features=False):
 c=[];conditions={}
 def add(command,**params):c.append(dict(command=command,params=params))
 for n,x in v.items():add('parameters.add',name=n,expression=str(x),unit='' if n in ('teeth','M','tapped') else 'mm')
 for n,e,u in [('rp','module * teeth / 2','mm'),('rb',f'rp*cos({PROFILE["pressure_angle"]})','mm'),('root',f'max(bore/2, rp - {PROFILE["root_factor"]}*module)','mm')]:add('parameters.add',name=n,expression=e,unit=u)
 add('component.create',name=body)
 add('sketch.create',plane='XY',name='Cone envelope (appearance, approximate)')
 add('sketch.line',points=[[0,'bore/2'],['-L','bore/2'],['-L','S/2'],['-G','D/2'],['-G','H/2'],[0,'H/2']],closed=True)
 add('sketch.finish');add('solid.revolve',axis='x',name='Cone envelope (appearance, approximate)',body_name=body)
 samples=int(PROFILE['samples']);pi=math.pi
 # Inverse trig returns an angle; divide by one degree for unitless degree arithmetic.
 # Store intermediate expressions once so geometry remains within expression-depth limits.
 for j in range(samples+1):
  add('parameters.add',name=f'r{j}',expression=f'root + (D/2-root)*{j}/{samples}',unit='mm')
  add('parameters.add',name=f'q{j}',expression=f'sqrt(max(0,pow(max(r{j},rb)/rb,2) - 1))',unit='')
  add('parameters.add',name=f'w{j}',expression=f'180/teeth - (90/teeth + tan({PROFILE["pressure_angle"]})*180/{pi} - {PROFILE["pressure_angle"]}) + q{j}*180/{pi} - atan(q{j}) / (1 deg)',unit='')
 for tooth in range(max(r['teeth'] for r in SIZES) if all_features else int(v['teeth'])):
  center=f'(360*({tooth}+0.5)/teeth)'
  def pt(rad,w,sign):return [f'{rad}*cos({center}{sign}{w})',f'{rad}*sin({center}{sign}{w})']
  points=[pt(f'r{j}',f'w{j}','-') for j in range(samples+1)]
  points += [pt('D',f'w{samples}','-'),pt('D',f'w{samples}','+')]
  points += [pt(f'r{j}',f'w{j}','+') for j in reversed(range(samples+1))]
  name=f'Bevel tooth surface {tooth+1} (appearance, approximate)'
  add('sketch.create',plane={'origin':['-L',0,0],'x_dir':[0,1,0],'y_dir':[0,0,1]},name=f'Involute space {tooth+1}')
  add('sketch.line',points=points,closed=True);add('sketch.finish')
  add('solid.extrude',distance='L-G',operation='cut',targets=[body],name=name)
  conditions[name]={'type':'parameter','parameter':'teeth','operator':'gt','expression':str(tooth)}
  if all_features:add('timeline.suppress',feature=name,suppressed=True)
 for m in sorted({r['M'] for r in SIZES}):
  name=f'Set screw M{m}'
  if all_features or v['tapped'] and v['M']==m:
   # Stop in the bore: a through cut also taps the opposite hub wall.
   add('solid.hole',depth='H/2',name=name,targets=[body],position=['-l2','H/2',0],direction=[0,-1,0],thread=f'M{m}')
   conditions[name]={'type':'all','conditions':[{'type':'parameter','parameter':'tapped','operator':'eq','expression':'1'},{'type':'parameter','parameter':'M','operator':'eq','expression':str(m)}]}
   if all_features:add('timeline.suppress',feature=name,suppressed=True)
 return c,conditions
