"""Build this family's table-driven parametric model."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
PKG = HERE / "model"
sys.path.insert(0,str(HERE.parents[4]))
from vendors.misumi.pin.parametric_common import build as shared_build,table_files
def build(out=None):return shared_build(HERE.parent,out)
if __name__=='__main__':build()
