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
    selections=[("BC",stroke,r) for stroke,r in M.ROWS.items()]+[(mount,stroke,r) for (mount,stroke),r in M.FOLDED.items()]
    for mount,stroke,r in selections:
        for lead in str(r["lead_choices"]).split("|"):
            for interface in M.INTERFACES:
                for sensor in ("C","D"):
                    code=f'{M.TYPE}-L{lead}-{stroke}-{mount}-{interface}-{sensor}'
                    yield code,M.parse(code).d

def geometry_interface(interface):
    row = M.INTERFACES[interface]
    return next(key for key, candidate in M.INTERFACES.items()
                if all(candidate[k] == row[k] for k in ("pcd", "pilot", "thread")))

def geometry_configurations():
    """Lead and sensor are ordering fields; interfaces retain their hole geometry."""
    for mount, stroke, r in ([("BC", st, r) for st, r in M.ROWS.items()]
                            + [(mt, st, r) for (mt, st), r in M.FOLDED.items()]):
        lead = str(r["lead_choices"]).split("|")[0]
        for interface in M.INTERFACES:
            if geometry_interface(interface) != interface:
                continue
            code = f"{M.TYPE}-L{lead}-{stroke}-{mount}-{interface}-C"
            yield f"{mount}-{stroke}-{interface}", M.parse(code).d

def write_package():
    rows=list(csv.DictReader((HERE.parent/"data/dimensions.csv").open()))
    pk.write_csv(PKG/"tables/dimensions.csv",["key"]+list(rows[0]),[[r["stroke"]]+list(r.values()) for r in rows])
    interfaces=list(csv.DictReader((HERE.parent/"data/interfaces.csv").open()))
    pk.write_csv(PKG/"tables/interfaces.csv",list(interfaces[0])+["geometry_interface"],[list(r.values())+[geometry_interface(r["key"])] for r in interfaces])
    folded=list(csv.DictReader((HERE.parent/"data/folded.csv").open()))
    pk.write_csv(PKG/"tables/folded.csv",["key"]+list(folded[0]),[[r["mount"]+r["stroke"]]+list(r.values()) for r in folded])
    manifest='format = "solidcraft-generator/2"\nid = "robot"\nname = "MISUMI screw drive robot"\nlicense = "CC0-1.0"\nmodel = "robot.sc"\n\n[[template]]\npattern = "{raw}"\n'
    # SolidCraft reads [rows] by configuration name; every code of a geometry configuration cites the same row.
    for name, r in geometry_configurations(): manifest+=f'\n[rows."{name}"]\nsource = "{r["source"]}"\npage = "{r["page"]}"\nstatus = "verified"\n'
    write_manifest(PKG/"generator.toml",manifest,{"raw":{"type":"text","min":1,"max":128,"escape":"[ -~]"}})
def build():
    d=next(geometry_configurations())[1]
    cols=[k for k,v in d.items() if isinstance(v,(int,float))]
    cmds=[{"command":"parameters.add","params":{"name":k,"expression":str(d[k]),"unit":"mm"}} for k in cols]
    sym=dict(d);sym.update({k:E(k) for k in cols})
    sym["base_pattern_count"]=E("base_pattern_count / (1 mm)")
    geometry=M.commands(M.Robot("Robot",sym))
    cmds+=geometry
    features=[f"Base pattern {j}" for j in range(1 if M.LAYOUT["single_base_row"] else 2)]
    features += ["Folded cover (appearance, approximate)"]
    rows=[(code,dict({"param:"+k:f"{r[k]} mm" for k in cols}, **{"suppress:"+f: (r["mount"]=="BC" if f=="Folded cover (appearance, approximate)" else r["base_intervals"]==0) for f in features})) for code,r in geometry_configurations()]
    pk.build_model(PKG,"robot.sc",cmds,cols,features,rows,lambda ids:[],next(geometry_configurations())[0])
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--package-only",action="store_true");args=ap.parse_args()
    write_package()
    if not args.package_only: build()
