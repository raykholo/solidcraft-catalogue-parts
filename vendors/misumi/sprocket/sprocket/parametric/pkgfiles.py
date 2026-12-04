"""Regenerate resolver tables and configuration provenance from catalogue data."""
import csv, shutil, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[5]))
from runtime.table import read_csv


def write_keyways(src, dst):
    """keyways.csv repeats `family` (one row per family and bore D), so the package table gets a leading unique `key` column
    "<family>/<D>". data/keyways.csv keeps its columns unchanged."""
    rows = read_csv(src)
    fields = ['key'] + list(rows[0])
    with Path(dst).open('w') as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator='\n'); w.writeheader()
        w.writerows({'key': f"{r['family']}/{r['D']}", **r} for r in rows)


def write_tables(pkg, data):
    """Copy the catalogue tables into the package; keyways.csv gets its key column."""
    pkg=Path(pkg); data=Path(data)
    (pkg/'tables').mkdir(parents=True,exist_ok=True)
    for p in data.glob('*.csv'):
        if p.name == 'keyways.csv':
            write_keyways(p, pkg/'tables'/p.name)
        else:
            shutil.copyfile(p,pkg/'tables'/p.name)


def write(pkg, data):
    pkg=Path(pkg); data=Path(data)
    write_tables(pkg, data)
    head=(pkg.parent/'package.toml.head').read_text()
    for r in read_csv(data/'sizes.csv'):
        head+=f'\n[rows."{r["code"]}"]\nsource = "{r["source"]}"\npage = "{r["page"]}"\nstatus = "published"\nnote = "Tooth flanks and other unspecified details are appearance, approximate."\n'
    (pkg/'generator.toml').write_text(head)

if __name__=='__main__':
    here=Path(__file__).resolve().parent
    write(here/'sprocket',here.parent/'data')
