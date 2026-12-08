"""Build configurations for all catalogue strokes and motor mounting positions."""
import sys,csv,argparse
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4])); sys.path.insert(0,str(HERE.parent/'src'))
import robot
from runtime.parametric import kit as pk
from runtime.parametric.manifest import write_manifest
PKG=HERE/'actuator'; MODEL='actuator.sc'
def main(package_only=False):
    PKG.mkdir(parents=True,exist_ok=True)
    rows=list(robot.TABLE.values()); cols=[k for k in rows[0] if k not in ('key','source','page','status')]
    for name in ('sizes.csv','options.csv','appearance.csv'):
        data=robot.rows(name); pk.write_csv(PKG/'tables'/name,list(data[0]),[list(r.values()) for r in data])
    text='format = "solidcraft-generator/2"\nid = "mgt12-actuator"\nname = "MISUMI built-in guide actuator"\nlicense = "CC0-1.0"\nmodel = "actuator.sc"\n\n[[template]]\npattern = "{raw}"\n'
    for r in rows: text+=f'\n[rows."{r["key"]}"]\nsource = "S1"\npage = "{r["page"]}"\nstatus = "needs_review"\n'
    write_manifest(PKG/'generator.toml',text,{'raw':{'type':'text','min':1,'max':128,'escape':'[ -~]'}})
    if package_only: return
    first=max(rows,key=lambda r:float(r["L"]))
    cmds=[{'command':'parameters.add','params':{'name':k,'expression':first[k],'unit':'mm' if k not in ('N','M','table_count') else ''}} for k in cols]
    cmds += [{'command':'component.create','params':{'name':'Actuator'}}]+robot.geometry()
    features=[f'Base hole {i} {sign}' for i in range(int(max(float(r["N"]) for r in rows)/2)-1) for sign in (-1,1)]+[f'Table hole {i} {sign}' for i in range(int(max(float(r["table_count"]) for r in rows)/2)) for sign in (-1,1)]
    configs=[]
    for r in rows:
        v={'param:'+k:r[k]+(' mm' if k not in ('N','M','table_count') else '') for k in cols}
        for i in range(int(max(float(r["N"]) for r in rows)/2)-1):
            for sign in (-1,1): v[f'suppress:Base hole {i} {sign}']=i>=float(r['N'])/2-1
        for i in range(int(max(float(r["table_count"]) for r in rows)/2)):
            for sign in (-1,1): v[f'suppress:Table hole {i} {sign}']=i>=float(r['table_count'])/2
        configs.append((r['key'],v))
    pk.build_model(PKG,MODEL,cmds,cols,features,configs,lambda ids:[],first['key'])
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--package-only',action='store_true');main(p.parse_args().package_only)
