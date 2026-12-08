"""Build table-selected, length-parameter-driven screw alternatives."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime import camcar_parametric
from runtime.parametric.build import run
PKG=HERE/HERE.parent.name


def build(out=None, package_only=False):
    """Build into the committed package, or into out/<package> when out is given."""
    pkg=PKG if out is None else Path(out)/PKG.name
    camcar_parametric.build(HERE.parent, pkg, package_only, lambda *a, **k: run(*a, **k))


def write_package():
    camcar_parametric.build(HERE.parent, PKG, package_only=True)


if __name__=='__main__':
    write_package() if '--package-only' in sys.argv else build()
