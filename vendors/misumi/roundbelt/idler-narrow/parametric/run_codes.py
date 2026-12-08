import sys,importlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric.harness import Harness,main
mod=importlib.import_module('vendors.misumi.roundbelt.'+HERE.parent.name+'.src.idler')
def support(harness,result,code):return mod.parse(code)
if __name__=='__main__':
 main(Harness(HERE.parent,HERE/'idler','idler.sc',support,[],[],[]),'misumi.roundbelt.'+HERE.parent.name,[])
