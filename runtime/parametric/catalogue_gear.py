"""Additive package authoring and faithfulness adapter for the MISUMI gear families.

No SolidCraft invocation during prepare: catalogue tables and source manifests can
be reviewed before CI builds the expression-driven configuration models.
"""
from pathlib import Path
import csv,importlib,json,shutil
from runtime import registry
from runtime.table import read_csv,num
from runtime.parametric.kit import build_model,package_files_json
from runtime.parametric.harness import Harness,main as harness_main,table_row
ROOT=Path(__file__).resolve().parents[2]

def write_table(path,rows):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)

def context(family):
 folder=ROOT/'vendors/misumi/gear'/family
 gen=registry.Generator(folder)
 return folder,gen,gen.module(family),gen.module('model')

def catalogue_codes(family):
 _,_,mod,_=context(family)
 if family=='bevel':
  for r in mod.SIZES:
   for typ in read_csv(mod.DATA/'types.csv'):
    if typ['kind']!=r['kind'] or typ['keyway']=='1':continue
    if typ['type']=='E-KGHS' and r['module']==1:continue
    for bore in str(r['bores']).split('|'):
     for hand in (['-L','-R'] if r['kind']=='spiral' else ['']):
      code=f"{typ['type']}{r['module']:.1f}-{r['model']}-{bore}{hand}"
      try:mod.parse(code)
      except ValueError:continue
      yield code
 else:
  for t in mod.TYPES.values():
   for module in sorted({r['module'] for r in mod.SECTIONS.values()}):
    head=f"{t['type']}{module:.1f}"
    if t['mode']=='fixed':
     for nominal in (100,300,500,1000):yield f'{head}-{nominal}-N'
     for machining in ('HT','ST','Z'):yield f'{head}-500-{machining}'
    elif t['mode']=='position':
     for nominal in (100,300,500,1000):yield f'{head}-{nominal}-HT-A20'
     yield f'{head}-500-ST-A20-B50-C50';yield f'{head}-500-Z-A20'
    elif t['mode']=='free':
     for machining in ('N','HT','ST','Z'):
      yield f'{head}-{machining}-374'+('' if machining=='N' else '-A23-B38-C100-D78')
     yield f'{head}-HT-980-A20-WMC'+('3' if module==1 else '5')
    else:
     for machining in ('HT','ST','Z'):yield f'{head}-{machining}-400-K5-B50'
     yield f'{head}-HT-980-K12-B50-MC'+('4' if module==1 else '6')

def row_key(r):return f"{r['kind']}/{r['module']:g}/{r['model']}"

def prepare(family, pkg=None):
 folder,gen,mod,model=context(family)
 pkg=Path(pkg) if pkg is not None else folder/'parametric'/f'gear-{family}'
 tables=pkg/'tables';tables.mkdir(parents=True,exist_ok=True)
 for f in (folder/'data').glob('*.csv'):
  rows=read_csv(f)
  if f.stem=='section':rows=[dict(key=f"{num(r['module']):g}/{r['stainless']}",**r) for r in rows]
  if f.stem=='length':rows=[dict(key=f"{num(r['module']):g}/{r['nominal']}",**r) for r in rows]
  if f.stem=='sizes':rows=[dict(key=row_key({k:num(v) for k,v in r.items()}),**r) for r in rows]
  if f.stem=='limits':rows=[dict(key='limits',**r) for r in rows]
  write_table(tables/f.name,rows)
 rows=[];configs=[]
 if family=='bevel':
  for code in catalogue_codes(family):
   s=mod.parse(code);values=model.values(s)
   rows.append(dict(code=code,row=row_key(s.row),description=s.description,material=mod.TYPES['E-'+''.join(ch for ch in code.split('-')[1] if ch.isalpha())]['material']+'; '+mod.TYPES['E-'+''.join(ch for ch in code.split('-')[1] if ch.isalpha())]['surface'],**values,source=s.row['source'],page=s.row['page'],status='needs_review'))
   configs.append((code,values))
  write_table(tables/'codes.csv',rows)
  refused=[]
  for cl in gen.codes():
   if not cl.valid:
    try:mod.parse(cl.code)
    except ValueError as e:refused.append(dict(code=cl.code,message=str(e)))
  write_table(tables/'refusals.csv',refused)
 else:
  for typ in mod.TYPES.values():
   for module in sorted({r['module'] for r in mod.SECTIONS.values()}):
    section=mod.SECTIONS[module,typ['stainless']]
    # Safe construction state: all optional holes have a valid face before suppression.
    s=mod.Rack(typ['type']+f'{module:.1f}',typ,section,mod.LIMIT['length_max'],'N',[])
    configs.append((s.code,model.values(s)))
 shutil.copy(folder/'parametric/generator.rhai',pkg/'generator.rhai')
 text=f'format = "solidcraft-generator/2"\nid = "gear-{family}"\nname = "MISUMI Economy {family} gears"\nlicense = "CC0-1.0"\nmodel = "gear-{family}.sc"\n\n[parameters]\nraw = {{ type = "text", min = 1, max = 128, escape = "[A-Za-z0-9./ -]" }}\n\n[[template]]\npattern = \'{{raw}}\'\n'
 for name,_ in configs:
  text+=f'\n[rows."{name}"]\nsource = "MISUMI FA Economy series catalogue 2025; see sources.toml"\npage = "'+('08-027 to 08-028' if family=='bevel' else '08-029 to 08-036')+'"\nstatus = "needs_review"\nnote = "Nominal dimensions; tooth root and bevel surface appearance are approximate."\n'
 (pkg/'generator.toml').write_text(text)
 (pkg/'configurations.json').write_text(json.dumps(configs,indent=1)+'\n')
 return pkg,configs

def build(family, pkg=None, model_builder=build_model):
 folder,gen,mod,model=context(family);pkg,configs=prepare(family,pkg)
 seed=next(v for n,v in configs if family!='bevel' or v['teeth']==40)
 if family=='rack':seed=dict(seed,L=mod.LIMIT['length_max'],holes=0,**{f'x{i+1}':mod.LIMIT['length_max']*(i+1)/(mod.LIMIT['K_max']+1) for i in range(mod.LIMIT['K_max'])})
 commands,conditions=model.geometry(seed,'Gear',True)
 features=list(conditions)
 rows=[]
 for name,vals in configs:
  r={f'param:{k}':str(v) for k,v in vals.items()}
  # Rules evaluate the complete row and drive these initial suppression values.
  r.update({f'suppress:{f}':True for f in features});rows.append((name,r))
 def rules(ids):
  out=[]
  for i,(feature,condition) in enumerate(conditions.items()):
   for on in (True,False):
    out.append(dict(id=f'f{i}-{on}',name=feature+str(on),condition=condition if on else dict(type='not',condition=condition),effect=dict(type='drive_suppression',feature=ids[feature],value=not on)))
  return out
 model_builder(pkg,f'gear-{family}.sc',commands,list(seed),features,rows,rules,configs[0][0])
 package_files_json(pkg,pkg.parent/f'gear-{family}.files.json')
 return pkg

def support(h,res,code,family):
 _,_,mod,_=context(family);s=res['support']
 if family=='bevel':
  row=table_row(h.pkg,'sizes',s['row'])
  typ=code.split('-')[1];typ=''.join(ch for ch in typ if ch.isalpha())
  if table_row(h.pkg,'types','E-'+typ)['material']=='Stainless steel':row['S']=row['S_stainless']
  return mod.Bevel(code,row,s['bore'],s['tapped'])
 return mod.Rack(code,table_row(h.pkg,'types',s['type']),table_row(h.pkg,'section',s['section']),s['L'],s['machining'],s['holes'],s['end_thread'],s['both'])

class GearHarness(Harness):
    def insert(self,code,res,out,tag):
        from runtime.parametric import cli
        out=Path(out);copy=out/f'{tag}.model.sc';host=out/f'{tag}.host.sc'
        name=res['properties']['part_number'];row='instance-'+name
        values={f'param:{k}':str(v) for k,v in res['parameters'].items()}
        _,error=cli([dict(command='config.row',params={'name':row,'from':res['configuration'],'values':values})],src=self.model,save=copy)
        if error:return None,f'configuration override: {error}'
        p=res['properties']
        commands=[dict(command='component.insert_design',params=dict(path=str(copy),configuration=row,name=name)),dict(command='component.metadata.set',params=dict(component=name,part_number=name,description=p['description'],material=p['material'])),dict(command='document.metadata.set',params=dict(values=dict(part_number=name,description=p['description'])))]
        _,error=cli(commands,save=host)
        return (None,f'insert_design: {error}') if error else (host,None)

    def run(self,outdir,only=None):
        from runtime.parametric import cli
        from runtime.parametric.harness import measure
        requested=self.rebuild;self.rebuild=[]
        results=super().run(outdir,only)
        self.rebuild=requested
        if only:return results
        out=Path(outdir)
        for index,(first,last) in enumerate(requested):
            entry={'from':first,'to':last}
            sa,_=self.resolve(first);sb,_=self.resolve(last)
            if sa[0]!='ok' or sb[0]!='ok':
                entry['error']='rebuild resolver refused a valid code'
                results['rebuild'].append(entry);continue
            commands=[]
            for name,res in [('from',sa[1]),('to',sb[1])]:
                commands.append(dict(command='config.row',params={'name':'rebuild-'+name,'from':res['configuration'],'values':{f'param:{k}':str(v) for k,v in res['parameters'].items()}}))
            commands += [dict(command='config.activate',params={'row':'rebuild-from'}),dict(command='config.activate',params={'row':'rebuild-to'})]
            changed=out/f'rebuild-{index}.sc'
            _,error=cli(commands,src=self.model,save=changed)
            if error:entry['error']=str(error)
            else:
                entry['changed']=measure(changed,out,f'rebuild-{index}')
                # Compare against the Python part, including the free code overrides.
                reference=next(row for row in results['codes'] if row['code']==last)
                entry['direct']=reference['python']
            results['rebuild'].append(entry)
        (out/'results.json').write_text(json.dumps(results,indent=1,default=str))
        return results


def run(family):
 folder,gen,mod,_=context(family);pkg=folder/'parametric'/f'gear-{family}'
 codes=[c.code for c in gen.codes() if c.valid]
 h=GearHarness(folder,pkg,f'gear-{family}.sc',lambda h,r,c:support(h,r,c,family),[],[(codes[0],codes[-1]),(codes[-1],codes[0])],[])
 harness_main(h,gen.id,[])
