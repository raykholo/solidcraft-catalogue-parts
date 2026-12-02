"""Write the v2 package tables/manifest and build its parameter-driven design."""
import argparse, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.bearing_housing_parametric import build as build_family, specification, write_package

def spec(): return specification(HERE.parent)
def build(): return build_family(HERE.parent)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--package-only',action='store_true');a=ap.parse_args()
    build_family(HERE.parent,package_only=a.package_only)
