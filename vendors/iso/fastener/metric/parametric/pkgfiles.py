"""Native source package derived only from the parent CSVs."""
from pathlib import Path
import csv,json,shutil
from runtime.registry import Generator
GEN=Path(__file__).resolve().parents[1]
PKG='metric'
def module():return Generator(GEN).module('fastener')
def write(pkg,folder=None):
 pkg=Path(pkg);t=pkg/'tables';t.mkdir(parents=True,exist_ok=True);s=module()
 for f in (GEN/'data').glob('*.csv'):
  rows=list(csv.reader(f.open()))
  if len({r[0] for r in rows[1:]})==len(rows)-1:shutil.copyfile(f,t/f.name);continue
  # Workshop tables need a unique first column: prefix a key built from the identifying columns.
  ident=[i for i,c in enumerate(rows[0]) if c in ('system','family','d')]
  with (t/f.name).open('w') as fh:
   w=csv.writer(fh,lineterminator='\n');w.writerow(['key']+rows[0])
   for r in rows[1:]:w.writerow(['-'.join(r[i] for i in ident)]+r)
 with (t/'configurations.csv').open('w') as fh:
  w=csv.writer(fh,lineterminator='\n');w.writerow(['key','family','d','H','B','source','page','status'])
  for (system,f,d),r in s.TABLE.items():w.writerow([f'{system}-{f}-{d:g}',f,d,r['H'],r['B'],r['source'],r['page'],'needs_review'])
 with (t/'aliases.csv').open('w') as fh:
  w=csv.writer(fh,lineterminator='\n');w.writerow(['code','configuration','L'])
  for b in s.all_parts():
   aliases=[b.code]
   if b.family=='7089':aliases.append(b.code.replace(' M',' '))
   if b.family=='7380':aliases.append(b.code.replace('7380','7380-1'))
   for a in aliases:w.writerow([a,b.key,b.L])
 text='''format = "solidcraft-generator/2"
id = "iso-fastener-metric"
name = "ISO metric fasteners"
license = "CC0-1.0"
model = "metric.sc"
[parameters]
raw = { type = "text", min = 1, max = 128, escape = "[ -~]" }
[[template]]
pattern = '{raw}'
'''
 for (system,f,d),r in s.TABLE.items():text+=f'\n[rows."{system}-{f}-{d:g}"]\nsource = "S1"\npage = {json.dumps(r["page"])}\nstatus = "needs_review"\n'
 (pkg/'generator.toml').write_text(text)
 shutil.copyfile(Path(__file__).parent/'generator.rhai',pkg/'generator.rhai')
