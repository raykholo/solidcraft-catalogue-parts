"""Build one dimensional model and every catalogue configuration."""
from pathlib import Path
import sys, importlib
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
sys.path.insert(0,str(ROOT))
from runtime.parametric.kit import build_model
b=importlib.import_module('vendors.misumi.bearing.'+HERE.parent.name+'.src.bearing')
pkg=HERE/HERE.parent.name
def build():
    parts=[b.parse(code) for code in b.ROWS]
    first=parts[0]
    cmds=b.commands(first)
    dims=[c['params']['name'] for c in cmds if c['command']=='parameters.add']
    rows=[(p.code,{'param:'+k:str(p.row[k]) for k in dims}) for p in parts]
    build_model(pkg,HERE.parent.name+'.sc',cmds,dims,[],rows,lambda ids:[],first.code)
if __name__=='__main__': build()
