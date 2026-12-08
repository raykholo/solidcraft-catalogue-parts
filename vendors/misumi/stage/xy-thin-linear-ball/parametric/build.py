"""Build one expression-driven configuration design and refresh package tables."""
import argparse
import csv
import json
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
sys.path.insert(0,str(HERE.parent/"src"))
import stage
from runtime.parametric import kit as pk

PKG=HERE/"stage"
UNITLESS={"feed1_turn","feed2_turn","mirror","flip","show_feed","disc","opposed"}

def all_parts():
    return [stage.parse(base+('' if o['option']=='default' else '-'+o['option'])) for base in stage.ROWS for o in stage.OPTIONS]

def parameters(s):
    return {k:v for k,v in s.parameters.items() if isinstance(v,(int,float))}

def write_package():
    parts=all_parts()
    # Export the original source tables as typed keyed tables for independent
    # reconstruction in the verdict harness. No source column is discarded.
    rows=[]
    for code,d in stage.ROWS.items():
        rows.append(dict(key=code,code=code,**d))
    def write(name,rows):
        pk.write_csv(PKG/"tables"/(name+".csv"),list(rows[0]),[list(r.values()) for r in rows])
    # Dict rows can have different insertion orders (appearance vs published
    # values). DictWriter preserves column identity instead of cell position.
    def dicts(name,rows):
        path=PKG/"tables"/(name+".csv");path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
    dicts("stages",rows)
    dicts("family",[dict(key="family",**stage.INFO)])
    dicts("holes",[dict(key=str(i),**h) for i,h in enumerate(stage.HOLES)])
    dicts("alterations",[dict(key=o['option'],**o) for o in stage.OPTIONS])
    dicts("configurations",[dict(key=s.code,base=s.base_code,option=s.option) for s in parts])
    title='MISUMI Economy '+stage.INFO['type']+' manual positioning stages'
    lines=['format = "solidcraft-generator/2"','id = "xy-thin-linear-ball-stage"',f'name = {json.dumps(title)}','license = "CC0-1.0"','model = "stage.sc"','[parameters]','raw = { type = "text", min = 1, max = 128, escape = "[ -~]" }','[[template]]','pattern = "{raw}"']
    for s in parts:
        lines += [f'[rows."{s.code}"]','source = "MISUMI Economy catalogue 2025; sources.toml"',f'page = "{stage.INFO["page"]}"','status = "needs_review"']
    (PKG/'generator.toml').write_text('\n'.join(lines)+'\n')

def build():
    parts=all_parts()
    first=max((s for s in parts if s.option=='default'),key=lambda s:s.d['width'])
    values={k:v for part in parts for k,v in parameters(part).items()}
    values.update(parameters(first))
    c=[{"command":"parameters.add","params":{"name":k,"expression":str(v),"unit":"" if k in UNITLESS else "mm"}} for k,v in values.items()]
    geometry,features=stage.commands(first,symbolic=True)
    from runtime.parametric.planes import catalogue_planes
    geometry,features,active_for = catalogue_planes(geometry,features,parts,parameters)
    c+=geometry
    rows=[]
    for s in parts:
        v={"param:"+k:str(x)+('' if k in UNITLESS else ' mm') for k,x in parameters(s).items()}
        active=active_for(stage.enabled(s),s)
        v.update({"suppress:"+name:name not in active for name in features})
        rows.append((s.code,v))
    pk.build_model(PKG,'stage.sc',c,list(values),features,rows,lambda ids:[],first.code)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--package-only',action='store_true');a=parser.parse_args()
    write_package()
    if not a.package_only:build()
