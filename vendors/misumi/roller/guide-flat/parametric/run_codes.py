from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from vendors.misumi.roller.parametric import run
if __name__=="__main__": run(HERE.parent)
