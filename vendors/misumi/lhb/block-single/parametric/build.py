#!/usr/bin/env python3
"""Build the parametric package block-single/ (tables, generator.toml, block-single.sc); generator.rhai is written by hand.

    python3 build.py [--package-only]        --package-only writes tables and generator.toml without SolidCraft
"""
import argparse
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4]))
from runtime.parametric import bearing_housing as pb

PKG = HERE / "block-single"


def write_package():
    pb.write_package(PKG, HERE.parent, "single")


def build():
    pb.build(PKG, HERE.parent, "single")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--package-only", action="store_true")
    if ap.parse_args().package_only:
        write_package()
    else:
        build()
