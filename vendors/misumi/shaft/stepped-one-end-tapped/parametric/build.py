"""Build the native parametric model and its package tables."""
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4]))
from runtime.parametric.kit import build_model
from vendors.misumi.shaft import economy_parametric

PKG = HERE / 'stepped-one-end-tapped'


def build(out=None):
    economy_parametric.build(HERE.parent, PKG, build_model, out)


if __name__ == '__main__':
    build()
