#!/usr/bin/env python3
"""Prepare catalogue package sources, or build the configured SolidCraft model."""
import argparse,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[5]))
from runtime.parametric.catalogue_gear import context
from runtime.package_export import export_parametric
if __name__ == '__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--prepare',action='store_true');a=ap.parse_args()
 export_parametric(context('bevel')[1],build_model=not a.prepare)
