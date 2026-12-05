"""Run all catalogue rows and rejections through the faithfulness harness."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric.harness import Harness,main
from vendors.misumi.pin.common import parse

def support_from(h,res,code):return parse(HERE.parent,code)
if __name__=='__main__':
    h=Harness(HERE.parent,HERE/'model','model.sc',support_from,[],[],[])
    main(h,'misumi.pin.tolerance-set-screw-pin',[])
