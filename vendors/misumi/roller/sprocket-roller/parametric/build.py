#!/usr/bin/env python3
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
PKG=HERE/HERE.parent.name
sys.path.insert(0,str(HERE.parents[4]))
from vendors.misumi.roller import parametric_support
def build():parametric_support.build(HERE.parent,PKG)
if __name__=='__main__':build()
