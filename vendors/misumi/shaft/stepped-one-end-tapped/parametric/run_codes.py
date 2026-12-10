"""Rhai resolution, configuration insertion and faithfulness output for every codes.txt code."""
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4]))
from vendors.misumi.shaft import economy_parametric

if __name__ == '__main__':
    economy_parametric.run_codes(HERE.parent, HERE / 'stepped-one-end-tapped', ('E-SFAA8-100-F5-P6-M3-N3', '120 mm', 'E-SFAA8-120-F5-P6-M3-N3'))
