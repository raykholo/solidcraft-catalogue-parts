#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[5]))
from runtime.parametric.catalogue_gear import run
if __name__ == '__main__':run('bevel')
