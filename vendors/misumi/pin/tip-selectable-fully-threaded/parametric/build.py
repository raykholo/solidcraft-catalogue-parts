from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from vendors.misumi.pin.shared.parametric import build
if __name__=='__main__': build(HERE.parent)
