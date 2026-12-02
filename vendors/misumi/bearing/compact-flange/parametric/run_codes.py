import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.bearing_housing_parametric import run
if __name__=='__main__':run(HERE.parent)
