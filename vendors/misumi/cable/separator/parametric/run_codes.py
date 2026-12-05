import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric.harness import Harness, main
F=HERE.parent
h=Harness(F,HERE/'separator','separator.sc',lambda h,res,code:h.gen.build(code)[0],[],[],{})
main(h,"misumi.cable.separator",{})
