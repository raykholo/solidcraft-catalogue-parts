"""One expression-driven rack design, used by Python and the parametric package."""
import math
from .rack import LIMIT,rows,END_TAPS
PROFILE={r['name']:r['value'] for r in rows('profile.csv')}

def values(s):
 r=s.section
 v={k:r[k] for k in ('W','H','h','module','M','d1','d2','Z1')}
 v.update(L=s.L,holes=len(s.holes),mode={'N':0,'HT':1,'ST':2,'Z':3}[s.machining],end_m=s.end_thread,end_count=(2 if s.both else 1) if s.end_thread else 0)
 v.update({f'x{i+1}':x for i,x in enumerate(s.holes)})
 for i in range(int(LIMIT['K_max'])):v.setdefault(f'x{i+1}',s.L/2)
 return v

def geometry(v,body,all_features=False):
 c=[];conditions={}
 def add(command,**params):c.append(dict(command=command,params=params))
 for n,x in v.items():add('parameters.add',name=n,expression=str(x),unit='' if n in ('holes','mode','end_count','end_m','M') else 'mm')
 # Keep the approximate root above the counterbore envelope with appearance clearance.
 # Tangency to a tooth trough can fragment the published counterbore floor.
 # Mathematical constants are dimensionless; appearance choices are table values.
 for n,expr,unit in [('pitch',f'{math.pi} * module','mm'),('root',f'max(h - {PROFILE["root_factor"]} * module, h/2 + d2/2 + {PROFILE["clearance"]} mm)','mm'),('top',f'pitch / 4 - (H-h) * tan({PROFILE["pressure_angle"]})','mm'),('bottom',f'pitch / 4 + (h-root) * tan({PROFILE["pressure_angle"]})','mm'),('n','ceil(L / pitch) + 1','')]:
  add('parameters.add',name=n,expression=expr,unit=unit)
 add('component.create',name=body)
 add('solid.box',length='n * pitch',width='W',height='root',corner=[0,'-W',0],operation='new',name='Root blank (appearance, approximate)',body_name=body)
 add('sketch.create',name='Tooth profile',plane={'origin':[0,0,0],'x_dir':[1,0,0],'y_dir':[0,0,1]})
 add('sketch.line',points=[['pitch/2-bottom','root'],['pitch/2+bottom','root'],['pitch/2+top','H'],['pitch/2-top','H']],closed=True)
 add('sketch.finish');add('solid.extrude',distance='W',operation='join',targets=[body],name='Tooth')
 add('solid.pattern.rectangular',features=['Tooth'],dir1=[1,0,0],count1='n',spacing1='pitch',name='Teeth')
 add('solid.box',length='n*pitch',width='W',height='H',corner=['L','-W',0],operation='cut',targets=[body],name='Length trim')
 def optional(name,condition,enabled,**kw):
  conditions[name]=condition
  if all_features or enabled:
   add('solid.hole',name=name,targets=[body],**kw)
   if all_features:add('timeline.suppress',feature=name,suppressed=True)
 def pc(n,op,e):return {'type':'parameter','parameter':n,'operator':op,'expression':str(e)}
 def both(*conds):return {'type':'all','conditions':list(conds)}
 for i in range(int(LIMIT['K_max'])):
  x=f'x{i+1}'
  for mode in (1,2,3):
   pos=[x,'-W/2',0] if mode==1 else [x,0,'h/2'];direction=[0,0,1] if mode==1 else [0,-1,0]
   if mode==3:
    optional(f'Counterbore {i+1}',both(pc('holes','gt',i),pc('mode','eq',3)),v['holes']>i and v['mode']==3,position=pos,direction=direction,diameter='d1',type='counterbore',cb_diameter='d2',cb_depth='Z1')
   else:
    for m in sorted({r['M'] for r in rows('section.csv')}):
     optional(f'Mount {mode} M{m} {i+1}',both(pc('holes','gt',i),pc('mode','eq',mode),pc('M','eq',m)),v['holes']>i and v['mode']==mode and v['M']==m,position=pos,direction=direction,thread=f'M{m}',depth=f'{m*LIMIT["tap_depth_factor"]} mm')
 for end in (1,2):
  for m in sorted({x for values in END_TAPS.values() for x in values}):
   optional(f'End {end} M{m}',both(pc('end_count','ge',end),pc('end_m','eq',m)),v['end_count']>=end and v['end_m']==m,position=[0 if end==1 else 'L','-W/2','h/2'],direction=[1 if end==1 else -1,0,0],thread=f'M{m}',depth=f'{m*LIMIT["end_depth_factor"]} mm')
 return c,conditions
