"""Build an editable SHS envelope, using the HG feature-pattern construction."""
import sys, importlib, shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[5];sys.path.insert(0,str(ROOT))
from runtime.parametric import kit as pk
from runtime.table import read_csv
HERE=Path(__file__).resolve().parent; PKG=HERE/'shs-guideway'
P=dict(length=1240,blocks=2,holes=21,end=20,WR=23,HR=20,P=60,d=7,D=11,h=9,H=36,H1=5.8,W=70,L=109,B=57,C=45,depth=9.1,rail_on=1,tapped=0,tap_depth=12,block_pattern=1,hole_pattern=1)
def write_package():
 PKG.mkdir(parents=True,exist_ok=True)
 for name,key in [('blocks','key'),('rails','size'),('options','key')]:
  rows=read_csv(HERE.parent/'data'/f'{name}.csv'); cols=list(rows[0]); pk.write_csv(PKG/'tables'/f'{name}.csv',['key']+[k for k in cols if k!='key'],[[r[key]]+[r[k] for k in cols if k!='key'] for r in rows])
 text='format = "solidcraft-generator/2"\nid = "shs-guideway"\nname = "THK SHS LM Guide"\nlicense = "CC0-1.0"\nmodel = "shs-guideway.sc"\n[parameters]\n'
 for k in list(P)+['bore_on','bore_pattern','tap_on','tap_pattern']:text+=f'{k} = {{ type = "decimal", min = 0, max = 10000 }}\n'
 text+='thread = { type = "text", default = "M8" }\nrail_thread = { type = "text", default = "M6" }\nraw = { type = "text", min = 1, max = 128, escape = "[ -~]" }\n'
 text+=r'''[[template]]
pattern = 'SHS{size: int 0..99}{type: LC|LV|LR|C|V|R}[{n: int 0..9999}][{qz: QZ}][{seal: KKHH|DDHH|ZZHH|SSHH|UU|SS|DD|ZZ|KK}][{pre: C0|C1}][{bm: M}][+{length: int 0..99999}L[{acc: UP|SP|H|P}][{tape: Z}][{joint: T}][{rm: M}][\-{parallel: IV|III|II|I}][{tap: K|W}]]'
[[template]]
pattern = '{raw}'
[rows.model]
source = "S1 THK General Catalog LM Guide"
page = "A1-98 to A1-105"
status = "needs_review"
'''
 (PKG/'generator.toml').write_text(text)
def build():
 c=[]
 def add(command,**params):c.append(dict(command=command,params=params))
 for k,v in P.items():add('parameters.add',name=k,expression=str(v),unit='' if k in ('blocks','holes','rail_on','tapped','block_pattern','hole_pattern') else 'mm')
 for k,v in [('thread','M8'),('rail_thread','M6')]:add('parameters.add',name=k,expression=v,unit='text')
 add('parameters.add',name='cx',expression='rail_on*length/2-(blocks-1)*(L+10 mm)/2',unit='mm')
 add('component.create',name='SHS')
 add('solid.box',length='length',width='WR',height='HR',corner=[0,'-WR/2',0],operation='new',body_name='Rail',name='Rail')
 for tap in (False,True):
  nm='Rail tap' if tap else 'Rail bore'
  add('sketch.create',plane={'origin':[0,0,0 if tap else 'HR'],'x_dir':[1,0,0],'y_dir':[0,1,0]},name=nm+' sketch');add('sketch.point',point=['end',0]);add('sketch.finish')
  if tap:add('solid.hole',sketch=nm+' sketch',thread='rail_thread',depth='tap_depth',targets=['Rail'],name=nm)
  else:add('solid.hole',sketch=nm+' sketch',diameter='d',type='counterbore',cb_diameter='D',cb_depth='h',targets=['Rail'],name=nm)
  add('solid.pattern.rectangular',features=[nm],dir1=[1,0,0],count1='holes',spacing1='P',name=nm+' pattern')
  add('timeline.suppress',feature=nm+' pattern',suppressed=True);add('timeline.suppress',feature=nm,suppressed=True)
 add('solid.box',length='L',width='W',height='H-H1',corner=['cx-L/2','-W/2','H1'],operation='new',body_name='Block 1',name='Block 1')
 add('solid.box',length='L+2 mm',width='WR',height='HR-H1',corner=['cx-L/2-1 mm','-WR/2','H1'],operation='cut',targets=['Block 1'],name='Block channel (appearance, approximate)')
 add('sketch.create',plane={'origin':[0,0,'H'],'x_dir':[1,0,0],'y_dir':[0,1,0]},name='Block holes')
 for x in ('cx-C/2','cx+C/2'):
  for y in ('-B/2','B/2'):add('sketch.point',point=[x,y])
 add('sketch.finish');add('solid.hole',sketch='Block holes',thread='thread',depth='depth',targets=['Block 1'],name='Block mounting threads')
 add('solid.pattern.rectangular',features=['Block 1','Block channel (appearance, approximate)','Block mounting threads'],dir1=[1,0,0],count1='blocks',spacing1='L+10 mm',name='Blocks')
 switches={'Rail':'rail_on','Rail bore':'bore_on','Rail bore pattern':'bore_pattern','Rail tap':'tap_on','Rail tap pattern':'tap_pattern','Blocks':'block_pattern'}
 # Derived switches are recalculated by the resolver, and remain editable parameters.
 for k,v in [('bore_on',1),('bore_pattern',1),('tap_on',0),('tap_pattern',0)]:
  c.insert(0,dict(command='parameters.add',params=dict(name=k,expression=str(v),unit='')))
 vals={f'param:{k}':str(v) for k,v in P.items()};vals.update({'param:thread':'M8','param:rail_thread':'M6'})
 for k,v in [('bore_on',1),('bore_pattern',1),('tap_on',0),('tap_pattern',0)]:vals['param:'+k]=str(v)
 for name,sw in switches.items():vals['suppress:'+name]=sw.startswith('tap')
 def rules(ids):
  return [dict(id=f'switch-{i}-{v}',name=name,condition=dict(type='parameter',parameter=sw,operator='eq',expression=str(v)),effect=dict(type='drive_suppression',feature=ids[name],value=not bool(v))) for i,(name,sw) in enumerate(switches.items()) for v in (0,1)]
 pk.build_model(PKG,'shs-guideway.sc',c,list(P)+['thread','rail_thread','bore_on','bore_pattern','tap_on','tap_pattern'],list(switches),[('model',vals)],rules,'model')
if __name__=='__main__':
 write_package()
 if '--package-only' not in sys.argv:build()
