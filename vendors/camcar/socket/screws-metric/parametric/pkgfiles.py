"""Derived configuration rows and package files; catalogue CSVs remain authoritative."""
import csv,json,shutil
from pathlib import Path
from runtime import registry

GEN=Path(__file__).resolve().parents[1]
PKG='camcar-metric'

def module():return registry.Generator(GEN).module('screw')

def variants():
    return [(s,d,full) for s in ('socket-head','button-head','flat-head','set-I','set-III') for d in ('HEX','TORXPLUS') for full in (False,True)]

def variant(b):
    v=module().parameters(b)
    return (b.family+'-'+b.point if b.family=='set' else b.family,b.drive,v['tl']==(v['L']-v['H'] if b.family=='flat-head' else v['L']))

def alias(b):
    s=module()
    return f'M{b.d:g} x {b.L:g} '+('Hex' if b.drive=='HEX' else 'TORX PLUS Drive')+' '+s.TITLE[b.family]+(f', Cup Point Type {b.point}' if b.point else '')

def write(pkg, folder=None):
    pkg=Path(pkg);t=pkg/'tables';t.mkdir(parents=True,exist_ok=True)
    s=module();parts=list(s.all_parts());keys=list(s.parameters(parts[0]))
    for f in (GEN/'data').glob('*.csv'):shutil.copyfile(f,t/f.name)
    with (t/'configurations.csv').open('w') as fh:
        w=csv.writer(fh,lineterminator='\n')
        w.writerow(['code','family','d','length','drive','point','style','description','tl_spec','engagement']+keys+['source','page','status'])
        for b in parts:
            w.writerow([b.canonical.upper(),b.family,b.d,b.L,b.drive,b.point or 'none',variant(b)[0],b.description,b.tl,b.T]+list(s.parameters(b).values())+['S9100',b.row['page']+'; p.45 Table M-2','needs_review'])
    with (t/'aliases.csv').open('w') as fh:
        w=csv.writer(fh,lineterminator='\n');w.writerow(['code','configuration'])
        for b in parts:
            for a in (b.canonical,alias(b)):w.writerow([a.upper(),b.canonical.upper()])
    lines=['format = "solidcraft-generator/2"','id = "camcar-metric"','name = "Camcar metric socket screws"','license = "CC0-1.0"','model = "camcar-metric.sc"','',
           '[parameters]', 'raw = { type = "text", min = 1, max = 128, escape = "[ -~]" }','',
           '[[template]]',"pattern = '{raw}'",'']
    for b in parts:
        lines += [f'[rows."{b.canonical.upper()}"]','source = "S9100 Camcar Socket Screws Technical Manual Rev 2024"',
                  'page = '+json.dumps(b.row['page']+'; p.45 Table M-2'),'status = "needs_review"',
                  'note = "Derived nominal configuration; appearance exceptions are listed in the parent manifest"','']
    (pkg/'generator.toml').write_text('\n'.join(lines))
