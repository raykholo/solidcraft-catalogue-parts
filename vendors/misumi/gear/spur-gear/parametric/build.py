#!/usr/bin/env python3
"""Build the expression-driven gear and catalogue configurations on a worker."""
import argparse,csv,shutil,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
sys.path.insert(0,str(ROOT))
from runtime import registry
from runtime.parametric.process import run_build
run = run_build
from runtime.parametric.manifest import write_manifest
GEN=registry.Generator(HERE.parent)
gear=GEN.module('gear')
PKG=HERE/'spur-gear'

def metadata(pkg=None):
 pkg = Path(pkg) if pkg is not None else PKG
 (pkg/"tables").mkdir(parents=True,exist_ok=True)
 for f in ['sizes','types','appearance']:
  shutil.copyfile(HERE.parent/'data'/f'{f}.csv',pkg/'tables'/f'{f}.csv')
 # Rhai table() uses the first column as its key.
 text='format = "solidcraft-generator/2"\nid = "spur-gear"\nname = "MISUMI Economy spur gears"\nlicense = "CC0-1.0"\nmodel = "spur-gear.sc"\n\n[[template]]\npattern = "{raw}"\n'
 for key,r in gear.SIZES.items():
  text+=f'\n[rows."{key}"]\nsource = "{r["source"]}"\npage = "{r["page"]}"\nstatus = "needs_review"\n'
 write_manifest(pkg/'generator.toml',text,{'raw':{'type':'text','min':1,'max':128,'escape':'[A-Za-z0-9. -]'}})

def build(pkg=None, out=None):
 pkg = Path(pkg) if pkg is not None else PKG
 work = Path(out) if out is not None else ROOT/'.lane/gear-parametric'
 work.mkdir(parents=True,exist_ok=True)
 metadata(pkg)
 s=gear.parse('E-GEAHB1.0-120-10-B-17');v=gear.values(s)
 cmds=[]
 unitless={'teeth','pressure','hub','keyed','tapped','M'}
 for k,x in v.items():
  cmds.append({'command':'parameters.add','params':{'name':k,'expression':str(x),'unit':'' if k in unitless else 'mm'}})
 cmds.append({'command':'component.create','params':{'name':'MISUMI spur gear'}})
 cmds+=gear.geometry(v,True)
 res=run(cmds,save=work/'stage.sc',workdir=work,detailed=True)
 ids={c['params']['name']:r['feature'] for c,r in zip(cmds,res) if c['command'].startswith('solid.') and isinstance(r,dict) and 'feature' in r}
 features=[f'Tooth {i} (appearance, approximate)' for i in range(120)]+['Hub','Keyway (appearance, approximate)']+[f'Tap M{m}' for m in (4,5,6)]
 cfg=[{'command':'config.configure','params':{'params':list(v),'features':features}}]
 for key,r in gear.SIZES.items():
  sh=r['shapes'][0];code=f"E-GEAHB{r['module']}-{r['teeth']}-{r['B']}-{sh}-{r['bore_min']}"
  vals=gear.values(gear.parse(code))
  pv={f'param:{k}':str(x) for k,x in vals.items()}
  for i in range(120):pv[f'suppress:Tooth {i} (appearance, approximate)']=i>=vals['teeth']
  pv.update({'suppress:Hub':not vals['hub'],'suppress:Keyway (appearance, approximate)':True})
  for m in (4,5,6):pv[f'suppress:Tap M{m}']=True
  cfg.append({'command':'config.row','params':{'name':key,'values':pv}})
 rules=[]
 def pc(k,op,x):return dict(type='parameter',parameter=k,operator=op,expression=str(x))
 conditions={f'Tooth {i} (appearance, approximate)':pc('teeth','gt',i) for i in range(120)}
 conditions.update({'Hub':pc('hub','eq',1),'Keyway (appearance, approximate)':pc('keyed','eq',1)})
 for m in (4,5,6):conditions[f'Tap M{m}']=dict(type='all',conditions=[pc('tapped','eq',1),pc('M','eq',m)])
 for i,(f,c) in enumerate(conditions.items()):
  for off in (False,True):
   rules.append(dict(id=f'rule-{i}-{int(off)}',name=f'{f} {off}',condition=dict(type='not',condition=c) if off else c,effect=dict(type='drive_suppression',feature=ids[f],value=off)))
 cfg += [{'command':'config.activate','params':{'row':next(iter(gear.SIZES))}},{'command':'config.row','params':{'name':'Default','delete':True}},{'command':'config.rule','params':{'rules':rules}}]
 run(cfg,src=work/'stage.sc',save=pkg/'spur-gear.sc',workdir=work,detailed=True)
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument('--metadata-only',action='store_true')
 ap.add_argument('--out',type=Path,default=ROOT/'.lane/gear-parametric')
 a=ap.parse_args()
 if a.metadata_only: metadata()
 else: build(out=a.out)
if __name__=='__main__':main()
