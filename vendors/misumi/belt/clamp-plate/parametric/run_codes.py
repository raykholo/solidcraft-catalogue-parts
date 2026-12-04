"""Compare every fixture through the shared faithfulness harness."""
import sys
from pathlib import Path
from importlib import import_module
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4]))
from runtime.parametric.harness import Harness, main
belt = import_module('vendors.misumi.belt.clamp-plate.src.belt')
def support_from(h, res, code):
    return belt.parse(code)
if __name__ == '__main__':
    h = Harness(HERE.parent, HERE/'model', 'model.sc', support_from, [], [], [])
    main(h, 'misumi.belt.clamp-plate', [])
