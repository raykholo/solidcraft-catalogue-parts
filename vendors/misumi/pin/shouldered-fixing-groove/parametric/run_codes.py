from pathlib import Path
import sys,importlib
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4];sys.path.insert(0,str(ROOT))
from runtime.parametric.harness import main
from runtime.parametric.pin import PinHarness,rebuild_pairs
p=importlib.import_module('.'.join(HERE.parent.relative_to(ROOT).parts)+'.src.part')
def support(runner,res,code):
 f=res['properties']['facts']
 return p.Part(f['code'],f['typ'],f['row'],f['P'],f['L'],f['W'])
h=PinHarness(HERE.parent,HERE/'shouldered-fixing-groove','model.sc',support,[],rebuild_pairs(HERE.parent),[])
if __name__=='__main__':main(h,'misumi.pin.shouldered-fixing-groove',[])
