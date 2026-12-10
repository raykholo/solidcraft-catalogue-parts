"""Rhai resolution, configuration insertion and faithfulness output for every codes.txt code."""
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4]))
from vendors.misumi.shaft import economy_parametric

if __name__ == '__main__':
    economy_parametric.run_codes(HERE.parent, HERE / 'ring-groove', ('E-SFAR8-100', '120 mm', 'E-SFAR8-120'))
