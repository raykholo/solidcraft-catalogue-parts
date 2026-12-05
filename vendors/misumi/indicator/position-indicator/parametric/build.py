#!/usr/bin/env python3
"""Build one native model with configuration rows and a suppressed CSE sleeve."""
import argparse
import os
from pathlib import Path
import shutil
import sys
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(ROOT))
from runtime.registry import Generator
from runtime.parametric.build import Spec, Unit, Row, run
from runtime.parametric import build as shared
from runtime.parametric.manifest import write_manifest
from runtime.table import read_csv
GEN = Generator(HERE.parent)
ref = GEN.module('indicator')
PKG = HERE / 'position-indicator'

def rows():
    out = {}
    for typ in ref.SIZES:
        opts = [''] + ['-' + x for x in ref.COLLARS] if typ[3]=='P' else ['-' + x for x in ref.BORES]
        for opt in opts:
            s = ref.parse(typ + '1' + opt)
            out[typ + (opt or '-bare')] = Row(ref.values(s), set() if s.sleeve else set(ref.SLEEVE_FEATURES))
    return out

def spec():
    rs = rows()
    first = next(iter(rs.values())).cells
    params = [(k,str(v),'' if k=='sleeve_enabled' else 'mm',k) for k,v in first.items()]
    units = [Unit([c],[c['params']['name']]) for c in ref.geometry(first)]
    # Configuration cells provide suppression, as in the reference collar builder.
    return Spec(PKG.name,params,[],units,rs,None,'Position indicator')

def package_files(pkg):
    (pkg/'tables').mkdir(parents=True,exist_ok=True)
    for f in (HERE.parent/'data').glob('*.csv'):
        shutil.copyfile(f,pkg/'tables'/f.name)
    text = 'format = "solidcraft-generator/2"\nid = "position-indicator"\nname = "MISUMI Economy position indicators"\nlicense = "CC0-1.0"\nmodel = "position-indicator.sc"\n'
    text += "\n[[template]]\npattern = '{raw}'\n"
    for key in rows():
        r = ref.SIZES[key[:6]]
        text += f'\n[rows."{key}"]\nsource = "{r["source"]}"\npage = "{r["page"]}"\nstatus = "needs_review"\n'
    write_manifest(pkg/'generator.toml',text,dict(raw=dict(type='text',min=1,max=128,escape='[ -~]')))
    shutil.copyfile(PKG/'generator.rhai',pkg/'generator.rhai') if pkg.resolve() != (PKG).resolve() else None

def build(pkg=PKG):
    pkg = Path(pkg)
    # SolidCraft runs go through this module's run, so a command capture can stub them.
    shared.build_model(spec(),pkg,os.environ.get('SC_CLI','solidcraft-cli'),lambda *a,**k: run(*a,**k))
    package_files(pkg)

if __name__ == '__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--out',default=str(HERE)); a=ap.parse_args()
    build(Path(a.out)/PKG.name)
