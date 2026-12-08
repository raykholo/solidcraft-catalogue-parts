"""Export source tables without claiming release verification."""
import csv,shutil
from pathlib import Path

def write(package, folder):
    package.mkdir(parents=True,exist_ok=True)
    source=folder/'parametric/extrusion'
    for name in ['generator.toml','generator.rhai']:
        shutil.copyfile(source/name,package/name)
    tables=package/'tables';tables.mkdir(exist_ok=True)
    for p in (folder/'data').glob('*.csv'):
        with p.open() as f: rows=list(csv.DictReader(f))
        for r in rows: r['status']='needs_review'
        with (tables/p.name).open('w') as f:
            w=csv.DictWriter(f,rows[0].keys(),lineterminator='\n');w.writeheader();w.writerows(rows)
