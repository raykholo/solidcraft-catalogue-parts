"""Rhai resolution, configuration insertion and faithfulness output for every codes.txt code."""
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4]))
from vendors.misumi.shaft import economy_parametric

if __name__ == '__main__':
    economy_parametric.run_codes(HERE.parent, HERE / 'stepped-both-ends', ('E-SFAH8-100-F5-P6-M3-T4', '120 mm', 'E-SFAH8-120-F5-P6-M3-T4'))
