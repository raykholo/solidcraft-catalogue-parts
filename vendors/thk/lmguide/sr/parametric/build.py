"""Native configuration branches adapted from HIWIN HG construction.

Each section shares free rail length and block count; all dimensions read CSV.
"""
from pathlib import Path
import sys, copy
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.registry import Generator
from runtime.parametric.kit import build_model
G=Generator(HERE.parent); B=G.module('build'); C=G.module('catalogue')
PKG=HERE/'sr'

def model_plan():
 cmds=[{'command':'component.create','params':{'name':'SR'}}]
 for n,e,u in [('length','1000','mm'),('blocks','2',''),('rowno','0',''),('block_length',str(next(iter(C.BLOCKS.values()))['L']),'mm')]:cmds.append({'command':'parameters.add','params':{'name':n,'expression':e,'unit':u}})
 features=[]; branches={}; patterns=[]
 for (size,typ),b in C.BLOCKS.items():
  for mode in ('block','set'):
   for tap in ('R','K','W'):
    if mode=='block' and tap!='R':continue
    if tap=='K' and int(size)>55:continue
    if tap=='W' and size not in ('15','20'):continue
    key=size+typ+'-'+mode+'-'+tap
    code='SR'+size+typ+'1UU'+('' if mode=='block' else '+1000L'+('Y' if size=='25' else '')+('' if tap=='R' else tap))
    state,cs=B.parse_build(code,False)
    # Seed one block; the native body pattern supplies the remaining blocks.
    if mode=='set':
     cs0=B.block_centres(state)[0]; shift='(length - (blocks - 1) * block_length) / 2'
     for c in cs:
      q=c['params'];name=q.get('name','')
      if c['command']=='solid.box' and q.get('body_name')=='Rail':q['length']='length'
      if name=='Rail hole' and c['command']=='sketch.create':pass
      if c['command']=='sketch.point' and q['point']==[state.end_distance,0]:q['point'][0]='(length - (floor((length - '+str(2*state.rail['Es'])+') / '+str(state.rail['P'])+')) * '+str(state.rail['P'])+') / 2'
      if name=='Rail holes':q['count1']='max(2, floor((length - '+str(2*state.rail['Es'])+') / '+str(state.rail['P'])+') + 1)'
      if name.startswith('Block') and c['command']=='solid.box':q['corner'][0]=shift+' + '+str(q['corner'][0]-cs0)
      if c['command']=='sketch.point' and q['point'][1]!=0:q['point'][0]=shift+' + '+str(q['point'][0]-cs0)
     cs.append({'command':'solid.pattern.rectangular','params':{'bodies':['Block 1'],'dir1':[1,0,0],'count1':'max(2, blocks)','spacing1':'block_length','name':'Block copies'}})
    for c in cs:
     q=c['params']
     if c['command']=='solid.box' and q.get('body_name')=='Block 1':
      q['length']='block_length'; q['corner'][0]=('('+shift+')' if mode=='set' else '0')+' - block_length / 2'
     if c['command']=='solid.box' and q.get('targets')==['Block 1'] and 'channel' in q.get('name',''):
      q['length']='block_length + 2'; q['corner'][0]=('('+shift+')' if mode=='set' else '0')+' - block_length / 2 - 1'
    names={c['params'][k] for c in cs for k in ('name','body_name') if k in c['params']}
    def rename(x):
     if isinstance(x,list):return [rename(v) for v in x]
     if isinstance(x,dict):return {k:rename(v) for k,v in x.items()}
     return key+' '+x if isinstance(x,str) and x in names else x
    cs=[rename(c) for c in cs if c['command'] not in ('component.create','component.metadata.set','document.metadata.set')]
    fs=[c['params']['name'] for c in cs if c['command'].startswith('solid.') or c['command']=='sketch.create']
    cmds+=cs;cmds.append({'command':'timeline.suppress','params':{'features':fs,'suppressed':True}})
    branches[key]=fs;features+=fs
    if mode=='set':patterns.append(key+' Block copies')
 configs=[(key,{'param:length':'1000 mm','param:blocks':'2','param:rowno':str(i),'param:block_length':str(C.BLOCKS[(key.split('-')[0].rstrip('WVTBS'),key.split('-')[0].lstrip('0123456789'))]['L'])+' mm',**{'suppress:'+f:f not in fs for f in features}}) for i,(key,fs) in enumerate(branches.items())]
 def rules(ids):
  result=[]
  for i,(key,fs) in enumerate(branches.items()):
   for feature,expr in [(key+' Block copies','blocks'),(key+' Rail holes','floor((length - '+str(2*C.RAILS[key.split('-')[0].rstrip('WVTBS')]['Es'])+') / '+str(C.RAILS[key.split('-')[0].rstrip('WVTBS')]['P'])+') + 1')]:
    if feature not in fs:continue
    for value,op in [(True,'lt'),(False,'ge')]:
     result.append({'id':feature.replace(' ','-')+str(value),'name':feature,'condition':{'type':'all','conditions':[{'type':'parameter','parameter':'rowno','operator':'eq','expression':str(i)},{'type':'parameter','parameter':'blocks' if feature.endswith('Block copies') else 'length','operator':op,'expression':'2' if feature.endswith('Block copies') else str(2*C.RAILS[key.split('-')[0].rstrip('WVTBS')]['Es']+C.RAILS[key.split('-')[0].rstrip('WVTBS')]['P'])}]},'effect':{'type':'drive_suppression','feature':ids[feature],'value':value}})
  return result
 return cmds,features,configs,rules

def build():
 cmds,features,configs,rules=model_plan()
 build_model(PKG,'sr.sc',cmds,['length','blocks','rowno','block_length'],features,configs,rules,configs[0][0])
if __name__=='__main__':build()
