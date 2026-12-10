"""Compare inserted configurations with Python, including catalogue row sweep."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4]))
from runtime.parametric.harness import Harness, main
from vendors.misumi.belt.timing.parametric.build import catalogue
from vendors.misumi.belt.timing.src.belt import parse
PKG = HERE/'timing-belt'
ROWS = {b.code: b for b in catalogue()}
def support_from(h, res, code):
    return parse(code)
if __name__ == '__main__':
    h = Harness(HERE.parent, PKG, 'timing-belt.sc', support_from, [],
                [('C-HTBN400S2M-60','C-TBN154L050')], [], extra_valid=list(ROWS))
    main(h, 'misumi.belt.timing', [])
