from pathlib import Path
import sys,importlib,csv
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4];sys.path.insert(0,str(ROOT))
from runtime.parametric.kit import build_model
PKG=HERE/'idler'
mod=importlib.import_module('vendors.misumi.roundbelt.'+HERE.parent.name+'.src.idler')
def prepare(build=False):
 pkg=PKG;(pkg/'tables').mkdir(parents=True,exist_ok=True)
 parts=[]
 for line in (HERE.parent/'codes.txt').read_text().splitlines():
  if line and not line.startswith('!'):parts.append(mod.parse(line))
 rows=[]
 for p in parts:
  v=mod.values(p)
  if not mod.WIDE:v.update(a=v['L']/2-v['R'],b=v['L']/2+v['R'],join=v['root']+v['R'])
  rows.append(dict(code=p.code,description=p.description,material=p.material,**v,source=p.row['source'],page=p.row['page'],status='needs_review'))
 with (pkg/'tables/codes.csv').open('w') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 text='format = "solidcraft-generator/2"\nid = "idler-narrow"\nname = "MISUMI round belt idler"\nlicense = "CC0-1.0"\nmodel = "idler.sc"\n[parameters]\nraw = { type = "text", min = 1, max = 80, escape = "[A-Za-z0-9./ -]" }\n[[template]]\npattern = "{raw}"\n'
 for p in parts:text+='\n[rows."'+p.code+'"]\nsource = "S1"\npage = "'+p.row['page']+'"\nstatus = "needs_review"\n'
 (pkg/'generator.toml').write_text(text)
 (pkg/'generator.rhai').write_text('''fn resolve(fields) {
 let code = fields.raw; code.trim(); code = code.to_upper();
 let r = table("codes", code);
 if r == () { return no_match(code); }
 #{configuration: code, parameters: #{}, properties: #{part_number: code, description: r.description, material: r.material, surface: "", facts: r}}
}
fn describe(configuration, parameters) {
 let r = table("codes", configuration);
 #{part_number: configuration, description: r.description, material: r.material, surface: ""}
}
fn no_match(raw) { return refuse("invalid", "Unsupported idler code, PD/R combination or option; starred rows are standard only. Bolt and nut additions are not specified."); }
''')
 if not build:return
 seed=next(p for p in parts if p.threaded)
 vals=mod.values(seed);cols=list(vals)
 cmds=[dict(command='parameters.add',params=dict(name=k,expression=str(v),unit='mm')) for k,v in vals.items()]
 cmds+=mod.geometry(seed,True)
 features=['Swaged shaft envelope','Shoulder','Male thread envelope']
 configs=[]
 for p,r in zip(parts,rows):
  v={'param:'+k:str(r[k]) for k in cols};v.update({'suppress:'+k:not p.threaded for k in features});configs.append((p.code,v))
 build_model(pkg,'idler.sc',cmds,cols,features,configs,lambda ids:[],seed.code)
def build():
 prepare(True)
if __name__=='__main__':prepare('--prepare' not in sys.argv)
