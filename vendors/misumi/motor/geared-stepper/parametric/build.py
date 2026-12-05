"""Build the native parameter model and catalogue configuration table; no SolidCraft execution on import."""
import argparse, importlib.util, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric import kit as pk
from runtime.parametric.manifest import write_manifest
spec=importlib.util.spec_from_file_location('motor_model',HERE.parent/'src/motor.py')
m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
PKG=HERE/HERE.parent.name
MODEL=HERE.parent.name+'.sc'
NUMBERS=[k for k in next(iter(m.ROWS.values())) if k not in ['code','thread','tip_thread','source','page','status']]
def write_package():
    rows=list(m.ROWS.values())
    pk.write_csv(PKG/'tables/motors.csv',list(rows[0]),[list(r.values()) for r in rows])
    text='format = "solidcraft-generator/2"\nid = "'+HERE.parent.name+'"\nname = "MISUMI Economy motors"\nlicense = "CC0-1.0"\nmodel = "'+MODEL+'"\n\n[[template]]\npattern = "{raw}"\n'
    for code,r in m.ROWS.items():
        text+='\n[rows."'+code+'"]\nsource = "'+r['source']+'"\npage = "'+r['page']+'"\nstatus = "verified"\n'
    write_manifest(PKG/'generator.toml',text,{'raw':{'type':'text','min':1,'max':128,'escape':'[ -~]'}})
def build():
    first=next(iter(m.ROWS.values()))
    flags=m.flags(first)
    thread=next((r['thread'] for r in m.ROWS.values() if r['thread']), '')
    flat=any(r['flat'] for r in m.ROWS.values())
    flags.update({k:k for k in NUMBERS})
    flags.update(_thread=thread,_flat=flat,_both_holes=bool(thread),_all_tips=bool(first['tip_thread']))
    geom=m.geometry(flags,'Motor body')
    params=[{'command':'parameters.add','params':{'name':k,'expression':str(first[k] or 1),'unit':'mm'}} for k in NUMBERS]
    features=['Shaft end M3 tap','Shaft end M5 tap'] if first['tip_thread'] else []
    if flat:features+=['Shaft flat']
    for x in [-1,1]:
        for y in [-1,1]:
            nm=f'Mount {x} {y}'
            if thread:features += [nm+' thread',nm+' bore']
    rows=[]
    for code,r in m.ROWS.items():
        v={'param:'+k:str(r[k] if r[k] else (1 if k in ['flat_length','depth','key_length'] else 0))+' mm' for k in NUMBERS}
        if r['tip_thread']:
            for tip in ['M3','M5']:v['suppress:Shaft end '+tip+' tap']=r['tip_thread']!=tip
        if flat:v['suppress:Shaft flat']=not bool(r['flat'])
        for x in [-1,1]:
            for y in [-1,1]:
                nm=f'Mount {x} {y}'
                if thread:
                    v['suppress:'+nm+' thread']=not bool(r['thread'])
                    v['suppress:'+nm+' bore']=bool(r['thread'])
        rows.append((code,v))
    pk.build_model(PKG,MODEL,params+geom,NUMBERS,features,rows,lambda ids:[],first['code'])
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--package-only',action='store_true');args=ap.parse_args()
    write_package()
    if not args.package_only:build()
