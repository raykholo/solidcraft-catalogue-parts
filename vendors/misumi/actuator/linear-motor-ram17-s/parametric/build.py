"""Build a single parameter-driven actuator design with stroke configurations."""
import sys, argparse
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(HERE.parent/"src"))
import actuator as a
from runtime.parametric import kit as pk
from runtime.parametric.manifest import write_manifest
PKG=HERE/HERE.parent.name
MODEL=HERE.parent.name+".sc"
PARAMS=[k for k,v in {**a.D,**a.A,**next(iter(a.STROKES.values()))}.items() if isinstance(v,(int,float))]
def write_package():
    for name in ("strokes","dimensions","options","appearance"):
        rows=a.rows(name+".csv")
        if name=="strokes":
            pk.write_csv(PKG/"tables"/(name+".csv"),["key"]+list(rows[0]),[[str(r["stroke"])]+list(r.values()) for r in rows])
        else: pk.write_csv(PKG/"tables"/(name+".csv"),["key"]+list(rows[0]),[["main"]+list(rows[0].values())])
    text='format = "solidcraft-generator/2"\nid = "'+HERE.parent.name+'"\nname = "MISUMI linear motor actuator"\nlicense = "CC0-1.0"\nmodel = "'+MODEL+'"\n'
    text+="\n[[template]]\npattern = '{raw}'\n"
    for y,r in a.STROKES.items():
        text+='\n[rows."'+str(y)+'"]\nsource = "S1"\npage = "'+str(r['page'])+'"\nstatus = "verified"\n'
    write_manifest(PKG/"generator.toml",text,{'raw':{'type':'text','min':1,'max':128,'escape':'[ -~]'}})
def build():
    maxrow=max(a.STROKES.values(),key=lambda r:r['P'])
    d={**a.D,**a.A,**maxrow}
    c=[{'command':'parameters.add','params':{'name':k,'expression':str(d[k]),'unit':'' if k in ('N','P') else 'mm','comment':'Catalogue table; appearance.csv values are approximate'}} for k in PARAMS]
    c.append({"command":"parameters.add","params":{"name":"ordering","expression":'""',"unit":"text","comment":"Ordering metadata"}})
    c.append({'command':'component.create','params':{'name':'Actuator'}})
    c+=a.geometry(d,'Actuator',True)
    names=[x['params']['name'] for x in c if x['command']=='solid.cylinder' and x['params']['name'].startswith('Mount ')]
    rows=[]
    for y,r in a.STROKES.items():
        vals={**a.D,**a.A,**r}
        cells={'param:'+k:str(vals[k]) for k in PARAMS}
        cells.update({'suppress:'+n:int(n.split()[1])>r['P'] for n in names})
        rows.append((str(y),cells))
    def rules(ids):
        result=[]
        for n in names:
            result.append({'id':n.replace(' ','-'),'name':n,'condition':{'type':'parameter','parameter':'P','operator':'lt','expression':n.split()[1]},'effect':{'type':'suppress','features':[ids[n]],'suppressed':True}})
        return result
    # Configuration rows suppress unused mounting stations. Stroke edits resolve a new row.
    pk.build_model(PKG,MODEL,c,PARAMS+["ordering"],names,rows,lambda ids:[],str(maxrow['stroke']))
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--package-only',action='store_true');args=ap.parse_args()
    write_package()
    if not args.package_only: build()
