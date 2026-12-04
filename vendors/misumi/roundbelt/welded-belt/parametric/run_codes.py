import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric.harness import Harness, main
import importlib.util
spec=importlib.util.spec_from_file_location('roundbelt_model',HERE.parent/'src/belt.py')
belt=importlib.util.module_from_spec(spec);sys.modules[spec.name]=belt;spec.loader.exec_module(belt)
def support_from(h,res,code): return belt.parse(code)
if __name__=='__main__':
    main(Harness(HERE.parent,HERE/'belt','belt.sc',support_from,[],[],[]),'misumi.roundbelt.welded-belt',[])
