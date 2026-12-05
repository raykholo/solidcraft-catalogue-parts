"""Export tables and v2 manifest from catalogue rows, no independent dimensions."""
import importlib, sys
from pathlib import Path
from dataclasses import asdict
from runtime.parametric.kit import write_csv
from runtime.parametric.manifest import write_manifest
import rows as rw
bu=importlib.import_module('vendors.misumi.lb.ball-bushing.src.bushing')
TEMPLATES=['E-LBB[{shape: F|K|H}][0:zero]{dr}[{length: L}]','{raw}']
def write_tables(pkg,data):
    t=pkg/'tables';t.mkdir(parents=True,exist_ok=True)
    from runtime.table import read_csv
    rr=read_csv(data/'dimensions.csv');hdr=list(rr[0])
    write_csv(t/'dimensions.csv',['key']+hdr,[[r['shape']+'-'+r['dr']]+[r[k] for k in hdr] for r in rr])
    vals=[]
    for typ,fam in bu.TYPES.items():
        for shape,dr in bu.TABLE:
            if shape!=fam: continue
            for suf in ('','L'):
                b=bu.parse(f'{typ}{dr}{suf}')
                vals.append([b.code,b.description,'Case equivalent to SUJ2, 58HRC~; electroless nickel plating',bu.TABLE[(fam,dr)]['source'],b.page])
    write_csv(t/'codes.csv',['key','description','material','source','page'],vals)
def write_toml(pkg,data,model_rows):
    lines=['format = "solidcraft-generator/2"','id = "ball-bushing"','name = "MISUMI Economy non-circulating ball bushings"','license = "CC0-1.0"','model = "ball-bushing.sc"','[parameters]','double = { type = "int", min = 0, max = 1 }']
    for tpl in TEMPLATES: lines += ['[[template]]',f"pattern = '{tpl}'"]
    for r in model_rows:
        lines += [f'[rows."{r["name"]}"]',f'source = "MISUMI Economy catalogue {r["source"]}, {r["page"]}"',f'page = "{r["page"]}"','status = "verified"']
    write_manifest(pkg/'generator.toml','\n'.join(lines),{'dr':{'type':'int','min':0,'max':99},'raw':{'type':'text','min':1,'max':80,'escape':'[A-Za-z0-9 _./-]'}})
