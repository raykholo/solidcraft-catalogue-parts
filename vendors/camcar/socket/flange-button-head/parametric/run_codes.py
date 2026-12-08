from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.camcar_parametric import proof
if __name__=='__main__': proof(HERE.parent)
