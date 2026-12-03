"""Compare inserted configurations with Python, including catalogue row sweep."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4]))
from runtime.parametric.harness import Harness, main
from runtime.table import read_csv
from vendors.misumi.belt.timing.src.belt import Belt
PKG = HERE/'timing-belt'
ROWS = {r['key']:r for r in read_csv(PKG/'tables'/'codes.csv')}
def support_from(h, res, code):
    r = ROWS[res['configuration']]
    return Belt(code, r['profile'], r['number'], r['nominal'], int(r['teeth']),
                *[float(r[n]) for n in ('pitch','width','thickness','tooth_height')], r['source'],r['page'])
if __name__ == '__main__':
    h = Harness(HERE.parent, PKG, 'timing-belt.sc', support_from, [],
                [('C-HTBN400S2M-60','C-TBN154L050')], [], extra_valid=list(ROWS))
    main(h, 'misumi.belt.timing', [])
