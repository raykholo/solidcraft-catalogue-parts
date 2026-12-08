"""Offline native package source export; release model built separately."""
import csv
from pathlib import Path

def write(out, folder=None):
    folder = Path(folder) if folder else Path(__file__).resolve().parent.parent
    p = folder / 'parametric'
    out = Path(out)
    (out / 'tables').mkdir(parents=True, exist_ok=True)
    data = (folder / 'data/sizes.csv').read_text()
    (out / 'tables/sizes.csv').write_text(data)
    (out / 'tables/designations.csv').write_text((folder / 'grammar/designations.csv').read_text())
    text = (p / 'package.toml.head').read_text()
    for r in csv.DictReader(data.splitlines()):
        text += f'\n[rows."{r["code"]}"]\nsource = "{r["source"]}"\npage = "{r["page"]}"\nstatus = "needs_review"\n'
    (out / 'generator.toml').write_text(text)
    (out / 'generator.rhai').write_text((p / 'generator.rhai').read_text())
