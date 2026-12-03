"""Build the same command geometry with catalogue configuration parameters."""
import sys, argparse, csv
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime import registry
from runtime.parametric import kit as pk
from runtime.parametric.manifest import write_manifest
G=registry.Generator(HERE.parent)
M=G.module("robot")
PKG=HERE/"robot"
class E(str):
    def _op(self,o,op): return E(f"({self} {op} {o})")
    def __add__(self,o): return self._op(o,"+")
    def __sub__(self,o): return self._op(o,"-")
    def __mul__(self,o): return self._op(o,"*")
    def __truediv__(self,o): return self._op(o,"/")
    def __neg__(self): return E(f"(-{self})")
def configurations():
    for stroke, r in M.ROWS.items():
        for lead in str(r["lead_choices"]).split("|"):
            for brand in "PMYT":
                for sensor in ("C", "D"):
                    code=f'{M.TYPE}-L{lead}-{stroke}-BC-{brand}{r["power"]}-{sensor}'
                    yield code, M.parse(code).d

def write_package():
    rows=list(csv.DictReader((HERE.parent/"data/dimensions.csv").open()))
    pk.write_csv(PKG/"tables/dimensions.csv",["key"]+list(rows[0]),[[r["stroke"]]+list(r.values()) for r in rows])
    interfaces=list(csv.DictReader((HERE.parent/"data/interfaces.csv").open()))
    pk.write_csv(PKG/"tables/interfaces.csv",list(interfaces[0]),[list(r.values()) for r in interfaces])
    manifest='format = "solidcraft-generator/2"\nid = "robot"\nname = "MISUMI screw drive robot"\nlicense = "CC0-1.0"\nmodel = "robot.sc"\n\n[[template]]\npattern = "{raw}"\n'
    for code, r in configurations(): manifest+=f'\n[rows."{code}"]\nsource = "S1"\npage = "{r["page"]}"\nstatus = "published"\n'
    write_manifest(PKG/"generator.toml",manifest,{"raw":{"type":"text","min":1,"max":128,"escape":"[ -~]"}})
def build():
    d=next(configurations())[1]
    cols=[k for k,v in d.items() if isinstance(v,(int,float))]
    cmds=[{"command":"parameters.add","params":{"name":k,"expression":str(d[k]),"unit":"mm"}} for k in cols]
    sym=dict(d);sym.update({k:E(k) for k in cols})
    sym["base_pattern_count"]=E("base_pattern_count / (1 mm)")
    geometry=M.commands(M.Robot("Robot",sym))
    cmds+=geometry
    features=[f"Base pattern {j}" for j in range(1 if M.LAYOUT["single_base_row"] else 2)]
    rows=[(code,dict({"param:"+k:f"{r[k]} mm" for k in cols}, **{"suppress:"+f: r["base_intervals"]==0 for f in features})) for code,r in configurations()]
    pk.build_model(PKG,"robot.sc",cmds,cols,features,rows,lambda ids:[],next(configurations())[0])
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--package-only",action="store_true");args=ap.parse_args()
    write_package()
    if not args.package_only: build()
