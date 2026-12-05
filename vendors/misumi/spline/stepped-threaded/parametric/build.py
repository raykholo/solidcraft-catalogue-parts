#!/usr/bin/env python3
"""Build the native ball spline model or refresh its package metadata only."""
import argparse
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PKG=HERE/'ball-spline'
sys.path.insert(0,str(HERE.parents[4]))
from vendors.misumi.spline import parametric as shared

def write_package():
    shared.write_package(HERE.parent, PKG)

def build(output=None):
    shared.build(HERE.parent, output or PKG)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--package-only',action='store_true');args=ap.parse_args()
    write_package()
    if not args.package_only:build()
