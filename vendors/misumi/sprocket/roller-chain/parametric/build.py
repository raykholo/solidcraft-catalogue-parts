"""Build five native generator/2 packages, one per chain topology."""
import argparse
import csv
import importlib
import shutil
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[5]
sys.path.insert(0,str(ROOT))
from runtime.sc import run_script
chain=importlib.import_module('vendors.misumi.sprocket.roller-chain.src.chain')
HERE=Path(__file__).resolve().parent
FAMILIES=['C-CHE','C-CHEL','C-CHET','E-JNT-L','E-JNT-T']

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--tables-only', action='store_true', help='Emit resolver inputs without running SolidCraft')
    a=ap.parse_args()
    for family in FAMILIES:
        joint=family.startswith('E-JNT')
        table=chain.CHAINS if family=='C-CHE' else chain.ATTACH
        pkg=a.out/family.lower()
        pkg.mkdir(parents=True,exist_ok=True)
        (pkg/'tables').mkdir(exist_ok=True)
        for source in (HERE.parent/'data').glob('*.csv'):
            shutil.copyfile(source, pkg/'tables'/source.name)
        columns=['pitch','roller','pin','inner','height','t','L1','L2','links']
        if family!='C-CHE': columns+=['C','X','Y','N','d']
        parts=[chain.parse(family+n+('' if joint else '-'+str(int(r['fixed'])))) for n,r in table.items()]
        commands=chain.commands(parts[0])
        commands.append({'command':'config.configure','params':{'params':columns}})
        for e in parts:
            values={f'param:{k}':str(e.links if k=='links' else e.spec[k]) for k in columns}
            commands.append({'command':'config.row','params':{'name':e.number,'values':values}})
        commands.append({'command':'config.activate','params':{'row':parts[0].number}})
        if not a.tables_only:
            run_script(commands,pkg,'chain')
        shutil.copyfile(HERE/'generator.rhai',pkg/'generator.rhai')
        pattern = family + '{number}' + ('' if joint else r'\-{links}')
        manifest=f'''format = "solidcraft-generator/2"
id = "{family.lower()}"
name = "MISUMI {family} chains"
license = "CC0-1.0"
model = "chain.sc"
[parameters]
number = {{ type = "text", min = 2, max = 3, escape = "[A-Z0-9]" }}
links = {{ type = "text", min = 1, max = 5, escape = "[0-9]" }}
[[template]]
pattern = '{pattern}'
'''
        for e in parts:
            manifest+=f'\n[rows."{e.number}"]\nsource = "{e.spec["source"]}"\npage = "{e.spec["page"]}"\nstatus = "labelled"\n'
        (pkg/'generator.toml').write_text(manifest)
        with (pkg/'tables'/'sizes.csv').open('w') as f:
            w=csv.writer(f);w.writerow(['number','minimum','maximum','step','joint','attached'])
            for e in parts:
                r=e.spec
                w.writerow([e.number,int(r.get('min_links',e.links)),int(r.get('max_links',e.links)),int(r.get('step',2)),int(joint),int(family!='C-CHE')])
if __name__=='__main__': main()
