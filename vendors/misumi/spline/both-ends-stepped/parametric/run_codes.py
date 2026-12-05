#!/usr/bin/env python3
"""Run the shared independent Rhai and native geometry faithfulness proof."""
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from vendors.misumi.spline.proof import main
if __name__=='__main__':main(HERE.parent)
