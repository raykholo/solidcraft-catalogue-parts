"""Build catalogue configurations with independently suppressible housing feature groups.

Each row is constructed from the Python form's table-driven geometry commands.
No mesh, vendor geometry or dimensional approximation is substituted for a row.
"""
import os, sys, importlib.util
from pathlib import Path
HERE=Path(__file__).resolve().parent
PKG = HERE / "support-unit"
sys.path.insert(0,str(HERE.parents[4]))
sys.path.insert(0,str(HERE))
import pkgfiles
from runtime.parametric.build import Spec, Unit, Row, build_model, run

def builder():
    spec=importlib.util.spec_from_file_location("bss_support",HERE.parent/"src/support.py")
    mod=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=mod
    spec.loader.exec_module(mod)
    return mod

def spec():
    mod=builder()
    units=[]; names={}
    for code in mod.TABLE:
        cmds=mod.commands(mod.parse(code))
        geometry=[c for c in cmds if c["command"].startswith(("solid.","sketch."))]
        features=[]
        for cmd in geometry:
            p=cmd["params"]
            if "name" in p:
                p["name"]=code+" "+p["name"]
                features.append(p["name"])
        units.append(Unit(geometry,features,temp=True))
        names[code]=set(features)
    all_names=set().union(*names.values())
    rows={code:Row({},all_names-features) for code,features in names.items()}
    return Spec("support-unit",[],[],units,rows,component="Support unit")

def build(out=None):
    pkg = PKG if out is None else Path(out) / PKG.name
    pkgfiles.write(pkg, HERE.parent)
    return build_model(spec(), pkg, os.environ.get("SC_CLI", "solidcraft-cli"), runner=run)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--metadata-only", action="store_true")
    args = ap.parse_args()
    if args.metadata_only:
        pkgfiles.write(PKG, HERE.parent)
    else:
        build()
