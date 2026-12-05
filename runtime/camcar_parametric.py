"""Native configuration model and unmodified verdict harness for Camcar screws."""
from pathlib import Path
import csv
import json
from runtime.camcar_socket import parse, commands
from runtime.parametric.build import Spec, Unit, Row, build_model
from runtime.parametric import kit
from runtime.sc import CLI

def build(folder, pkg=None, package_only=False, runner=None):
    """Write the package tables, manifest and script; build the model too unless package_only."""
    folder=Path(folder);name=folder.name;pkg=Path(pkg) if pkg else folder/'parametric'/name
    (pkg/'tables').mkdir(parents=True,exist_ok=True)
    entries=[]
    for line in (folder/'codes.txt').read_text().splitlines():
        if not line or line.startswith('!'): continue
        code=line.split('  #')[0];s=parse(folder/'data',code);entries.append((code,s))
    variants={}
    for code,s in entries: variants.setdefault((s.thread['key'],s.drive),s)
    units=[];features={}
    for i,(key,s) in enumerate(variants.items()):
        prefix=f'V{i}_';body=f'Screw{i}'
        cs=commands(s,parameter=True,prefix=prefix,body=body,metadata=False)
        names=[prefix+x for x in ('Body','Thread','Drive')]
        units.append(Unit(cs,names,temp=True));features[key]=set(names)
    all_features=set().union(*features.values());rows={};table=[]
    for code,s in entries:
        rows[code]=Row({'length':s.L,'thread_length':s.thread_length},all_features-features[(s.thread['key'],s.drive)])
        table.append({'code':code,'description':s.description,'length':s.L,'thread_length':s.thread_length,'source':'S2024','page':s.head['page']})
    spec=Spec(name=name,params=[('length','19.05','mm','catalogue length'),('thread_length','19.05','mm','catalogue thread length')],derived=[],units=units,rows=rows,first_values=False)
    if not package_only:
        build_model(spec,pkg,CLI,runner)
    with (pkg/'tables/codes.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(table[0]));w.writeheader();w.writerows(table)
    refusals=[]
    for line in (folder/'codes.txt').read_text().splitlines():
        if line.startswith('!'):
            code=line[1:].split('  #')[0].strip()
            try:parse(folder/'data',code)
            except ValueError as ex:refusals.append({'code':code,'message':str(ex)})
    with (pkg/'tables/refusals.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['code','message']);w.writeheader();w.writerows(refusals)
    (pkg/'generator.toml').write_text(f'''format = "solidcraft-generator/2"
id = "{name}"
name = "Camcar {name}"
license = "CC0-1.0"
model = "{name}.sc"
[parameters]
raw = {{ type = "text", min = 1, max = 128, escape = "[A-Za-z0-9#./ -]" }}
[[template]]
pattern = '{{raw}}'
''')
    (pkg/'generator.rhai').write_text('''fn resolve(f) {
 let c=f.raw;
 let r=table("codes",c);
 if r==() {
  let e=table("refusals",c);
  if e!=() { return refuse("invalid",e.message); }
  return refuse("invalid","Designation is absent from catalogue standard combinations");
 }
 #{configuration:c, parameters:#{length:r.length, thread_length:r.thread_length}, properties:#{part_number:c,description:r.description}}
}
fn fields(configuration, parameters) { #{raw:configuration} }
''')

def proof(folder):
    folder=Path(folder)
    def part(R,res,code):
        # All dimension and designation data remain in the cited source tables.
        return parse(folder/'data',res['configuration'])
    sample=next(l for l in (folder/'codes.txt').read_text().splitlines() if l and not l.startswith('!'))
    g=kit.Gen(gid='camcar.socket.'+folder.name,sample=sample,pkg=folder/'parametric'/folder.name,model=folder.name+'.sc',part_from_result=part)
    kit.main(g)
