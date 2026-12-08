"""Build a single parameter-driven circular storage model and catalogue rows."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
PKG = HERE / "belt"
sys.path.insert(0, str(HERE.parents[4]))
sys.path.insert(0, str(HERE.parent / 'src'))
from runtime.parametric.kit import build_model
from belt import geometry, TYPES

def build():
    pkg = HERE / 'belt'
    cmds = [{'command':'parameters.add','params':dict(name=n,expression=e,unit='mm')} for n,e in [('width','20'),('inner','800'),('thickness','0.9')]]
    cmds += [{'command':'component.create','params':{'name':'Belt'}}] + geometry('width','inner','thickness')
    rows = [(t, {'param:width':'20 mm', 'param:inner':'800 mm', 'param:thickness':str(r['thickness'])+' mm'}) for t,r in TYPES.items()]
    build_model(pkg, 'belt.sc', cmds, ['width','inner','thickness'], [], rows, lambda ids: [], rows[0][0])

if __name__ == '__main__': build()
