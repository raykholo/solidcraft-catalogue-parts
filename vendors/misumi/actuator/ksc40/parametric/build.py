from pathlib import Path
import sys, importlib.util
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric import kit as pk
spec=importlib.util.spec_from_file_location("actuator",HERE.parent/"src/actuator.py")
m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
PKG=HERE/"ksc40"
def build():
    rows=list(m.ROWS.values()); first=max(rows,key=lambda r:r["n"])
    feats=[f"{kind} {i} {side}" for i in range(int(first["n"])) for side in (-1,1) for kind in ("Mount","Counterbore")]
    configs=[]
    for r in rows:
        v={"param:"+k:str(r["ml" if k == "motor_length" else k])+" mm" for k in m.PARAMS}
        for i in range(int(first["n"])):
            for side in (-1,1):
                for kind in ("Mount","Counterbore"):v[f"suppress:{kind} {i} {side}"] = i >= r["n"]
        configs.append((r["code"],v))
    pk.build_model(PKG,"ksc40.sc",m.geometry(first,True),m.PARAMS,feats,configs,lambda ids:[],rows[0]["code"])
if __name__=="__main__":build()
