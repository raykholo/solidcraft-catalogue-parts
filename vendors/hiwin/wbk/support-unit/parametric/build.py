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
COLUMNS=['d1','D','D1','D2','L','L1','L2','A','W','X','Y','Z']

def write_package():
    rows=list(U.ROWS.values())
    pk.write_csv(PKG/'tables/units.csv',['key']+list(rows[0]),[[r['code']]+list(r.values()) for r in rows])
    lines=['format = "solidcraft-generator/2"', 'id = "hiwin-wbk-support-unit"',f'name = "HIWIN {U.FAMILY} support unit"','license = "CC0-1.0"','model = "support-unit.sc"','', '[parameters]', 'raw = { type = "text", min = 1, max = 128, escape = "[ -~]" }', '', '[[template]]', "pattern = '{raw}'", '']
    for cl in G.codes():
        if not cl.valid: continue
        r=U.parse(cl.code).d
        lines += [f'[rows."{cl.code}"]','source = "S1, sources.toml"',f'page = "{r["page"]}"','status = "verified"','']
    (PKG/'generator.toml').write_text('\n'.join(lines))

def build():
    first=next(iter(U.ROWS.values()))
    c=[dict(command='parameters.add',params=dict(name=k,expression=str(first[k]),unit='mm')) for k in COLUMNS]
    c+=U.geometry({k:k for k in COLUMNS},'Support unit')
    holes=U.read_csv(HERE.parent/'data/holes.csv')
    features=[f'{kind} {h["key"]}' for h in holes for kind in ('Mounting hole','Mounting counterbore')]
    rows=[]
    for cl in G.codes():
        if not cl.valid: continue
        r=U.parse(cl.code).d
        vals={'param:'+k:f'{r[k]} mm' for k in COLUMNS}
        for h in holes:
            disabled=h['group'] not in ('both','large' if r['d1']>=35 else 'small')
            for kind in ('Mounting hole','Mounting counterbore'): vals[f'suppress:{kind} {h["key"]}']=disabled
        rows.append((cl.code,vals))
    pk.build_model(PKG,'support-unit.sc',c,COLUMNS,features,rows,lambda ids:[],first['code'])

if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--package-only',action='store_true'); a=ap.parse_args()
    write_package()
    if not a.package_only: build()
