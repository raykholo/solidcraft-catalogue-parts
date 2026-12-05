"""Build tables, manifest and configuration-driven support-unit model."""
import sys, argparse
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric import kit as pk
from runtime.registry import Generator
G=Generator(HERE.parent)
U=G.module('housing')
PKG=HERE/'support-unit'
COLUMNS=['d1','L','B','H','b','h','B1','H1','P','X','Y','Z']

def write_package():
    rows=list(U.ROWS.values())
    pk.write_csv(PKG/'tables/units.csv',['key']+list(rows[0]),[[r['code']]+list(r.values()) for r in rows])
    lines=['format = "solidcraft-generator/2"', 'id = "hiwin-lfa-support-unit"',f'name = "HIWIN {U.FAMILY} support unit"','license = "CC0-1.0"','model = "support-unit.sc"','', '[parameters]', 'raw = { type = "text", min = 1, max = 128, escape = "[ -~]" }', '', '[[template]]', "pattern = '{raw}'", '']
    for cl in G.codes():
        if not cl.valid: continue
        r=U.parse(cl.code).d
        lines += [f'[rows."{cl.code}"]','source = "S1, sources.toml"',f'page = "{r["page"]}"','status = "verified"','']
    (PKG/'generator.toml').write_text('\n'.join(lines))

def build():
    first=next(r for r in U.ROWS.values() if r['Y'] is not None)
    c=[dict(command='parameters.add',params=dict(name=k,expression=str(first[k] if first[k] is not None else first['X']*2 if k=='Y' else first['H1']/2),unit='mm')) for k in COLUMNS]
    c+=U.geometry({k:k for k in COLUMNS},'Support unit')
    rows=[]
    features=['Mounting counterbore 00; longitudinal placement (appearance, approximate)','Mounting counterbore 10; longitudinal placement (appearance, approximate)']
    for cl in G.codes():
        if not cl.valid: continue
        r=U.parse(cl.code).d
        vals={'param:'+k:f"{r[k] if r[k] is not None else r['X']*2 if k=='Y' else r['H1']/2} mm" for k in COLUMNS}
        vals.update({'suppress:'+name:r['Y'] is None for name in features})
        rows.append((cl.code,vals))
    pk.build_model(PKG,'support-unit.sc',c,COLUMNS,features,rows,lambda ids:[],first['code'])

if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--package-only',action='store_true'); a=ap.parse_args()
    write_package()
    if not a.package_only: build()
