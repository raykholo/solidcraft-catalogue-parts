"""Generate native package metadata and tables from the catalogue CSV."""
from pathlib import Path
import sys, csv, json, shutil
sys.path.insert(0,str(Path(__file__).resolve().parents[5]))
from runtime.registry import Generator
from runtime.table import read_csv, num

def write(pkg,folder):
 pkg,folder=Path(pkg),Path(folder)
 (pkg/'tables').mkdir(parents=True,exist_ok=True)
 mod=Generator(folder).module('part')
 rows=read_csv(folder/'data/sizes.csv')
 for r in rows: r['description_tail']=mod.tail({k:num(v) for k,v in r.items()})
 with (pkg/'tables/sizes.csv').open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 shutil.copyfile(folder/'data/appearance.csv',pkg/'tables/appearance.csv')
 text=f'format = "solidcraft-generator/2"\nid = "{folder.name}"\nname = "MISUMI bearing {folder.name}"\nlicense = "CC0-1.0"\nmodel = "{folder.name}.sc"\n'
 text+='\n[parameters]\nraw = { type = "text", min = 1, max = 128, escape = "[A-Za-z0-9.-]" }\n'
 for pattern in ['{type: E-CLBUB|E-CLBUM|E-CLBUS|E-CLBPB|E-CLBPM|E-CLBPS|E-CLBU|E-CLBP}{bore: int 0..99}\\-{outside: int 0..99}\\-{length: decimal 0..1000 digits 6}', '{raw}']:
  text+='\n[[template]]\npattern = '+"'"+pattern+"'\n"
 for r in rows:
  text+='\n[rows.'+json.dumps(r['code'])+']\nsource = "MISUMI FA Economy series Products Catalog 2025, S1"\npage = '+json.dumps(r['page'])+'\nstatus = "needs_review"\nnote = "Published catalogue row; release verification pending."\n'
 (pkg/'generator.toml').write_text(text)
 authored=folder/'parametric'/folder.name/'generator.rhai'
 if authored.resolve()!=(pkg/'generator.rhai').resolve(): shutil.copyfile(authored,pkg/'generator.rhai')
if __name__=='__main__':
 folder=Path(__file__).resolve().parents[1];write(folder/'parametric'/folder.name,folder)
