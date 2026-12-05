"""Build one native bracket model, its configuration table and resolver package."""
import argparse,importlib.util,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric import kit as pk
from runtime.parametric.manifest import write_manifest
spec=importlib.util.spec_from_file_location('bracket_model',HERE.parent/'src/housing.py')
m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
PKG=HERE/HERE.parent.name
MODEL=HERE.parent.name+'.sc'
COLUMNS=['h','D','PCD','C','W','V','H1','H2','F','P','T','d1']
THREADS=sorted({r['M'] for r in m.ROWS.values() if r['M']})
CLEARANCE=any(r['V'] for r in m.ROWS.values())
FEATURES=['Motor thread '+t for t in THREADS]+([f'Motor through hole {i}' for i in range(1,5)] if CLEARANCE else [])
def write_package():
    rows=list(m.ROWS.values())
    pk.write_csv(PKG/'tables/brackets.csv',list(rows[0]),[list(r.values()) for r in rows])
    text='format = "solidcraft-generator/2"\nid = "'+HERE.parent.name+'"\nname = "MISUMI Economy motor brackets"\nlicense = "CC0-1.0"\nmodel = "'+MODEL+'"\n\n[[template]]\npattern = "{raw}"\n'
    for code,r in m.ROWS.items():
        text+='\n[rows."'+code+'"]\nsource = "'+r['source']+'"\npage = "'+r['page']+'"\nstatus = "verified"\n'
    write_manifest(PKG/'generator.toml',text,{'raw':{'type':'text','min':1,'max':128,'escape':'[ -~]'}})
def values(r):
    return {k:str(r[k])+' mm' for k in COLUMNS}
def geometry():
    first=next(iter(m.ROWS.values()))
    params=[{'command':'parameters.add','params':{'name':k,'expression':str(first[k]),'unit':'mm'}} for k in COLUMNS]
    symbolic=dict(first,**{k:k for k in COLUMNS},_pcd=bool(first['PCD']),_clearance=CLEARANCE)
    return params+m.geometry(symbolic,'Bracket body',threads=THREADS,all_features=True)
def build():
    rows=[]
    for code,r in m.ROWS.items():
        v={'param:'+k:val for k,val in values(r).items()}
        for t in THREADS:v['suppress:Motor thread '+t]=r['M']!=t
        if CLEARANCE:
            for i in range(1,5):v[f'suppress:Motor through hole {i}']=bool(r['M'])
        rows.append((code,v))
    pk.build_model(PKG,MODEL,geometry(),COLUMNS,FEATURES,rows,lambda ids:[],next(iter(m.ROWS)))
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--package-only',action='store_true');args=ap.parse_args()
    write_package()
    if not args.package_only:build()
