"""Build one native, configured actuator model from its catalogue tables."""
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from vendors.misumi.robot import parametric
PKG=HERE/HERE.parent.name
def build(): parametric.build(HERE.parent, PKG, '--package-only' in sys.argv)
if __name__=='__main__': build()
