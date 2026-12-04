"""Compare every fixture through Python and the native configured model."""
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from vendors.misumi.robot.parametric import proof
GEN=proof(HERE.parent)
if __name__=='__main__':
    from runtime.parametric import kit
    kit.main(GEN)
