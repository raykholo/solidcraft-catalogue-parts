"""Regenerate resolver tables and configuration provenance from catalogue data."""
import shutil, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[5]))
from runtime.table import read_csv


def write(pkg, data):
    pkg=Path(pkg); data=Path(data)
    (pkg/'tables').mkdir(parents=True,exist_ok=True)
    for p in data.glob('*.csv'):
        shutil.copyfile(p,pkg/'tables'/p.name)
    head=(pkg.parent/'package.toml.head').read_text()
    for r in read_csv(data/'sizes.csv'):
        head+=f'\n[rows."{r["code"]}"]\nsource = "{r["source"]}"\npage = "{r["page"]}"\nstatus = "published"\nnote = "Tooth flanks and other unspecified details are appearance, approximate."\n'
    (pkg/'generator.toml').write_text(head)

if __name__=='__main__':
    here=Path(__file__).resolve().parent
    write(here/'sprocket',here.parent/'data')
