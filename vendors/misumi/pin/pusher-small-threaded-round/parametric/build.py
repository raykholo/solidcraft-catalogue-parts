"""Build or refresh this family's portable parametric package."""
from pathlib import Path
import sys,argparse
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric.pin import build as build_family,write_package
PKG=HERE/HERE.parent.name


def build():
    build_family(HERE.parent, PKG)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--package-only',action='store_true')
    args=parser.parse_args()
    if args.package_only:write_package(HERE.parent, PKG)
    else:build()
