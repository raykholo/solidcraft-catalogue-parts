#!/usr/bin/env python3
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from vendors.misumi.roller.parametric_support import prepare
if __name__=='__main__':prepare(HERE.parent)
