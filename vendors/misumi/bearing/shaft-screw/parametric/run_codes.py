from pathlib import Path
import sys,importlib
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric.harness import Harness,main
b=importlib.import_module('vendors.misumi.bearing.'+HERE.parent.name+'.src.bearing')
def support(h,res,code): return b.Part(code,res['properties']['facts'])
h=Harness(HERE.parent,HERE/HERE.parent.name,HERE.parent.name+'.sc',support,[],[(list(b.ROWS)[0],list(b.ROWS)[-1])],[])
if __name__=='__main__': main(h,'misumi.bearing.'+HERE.parent.name,[])
