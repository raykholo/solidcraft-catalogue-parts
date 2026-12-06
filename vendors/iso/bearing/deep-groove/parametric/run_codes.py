#!/usr/bin/env python3
"""Independent table/Rhai resolution, insertion, spec and geometry comparison."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4]))
from runtime.parametric.harness import Harness, main
from runtime.table import read_csv
from runtime.registry import Generator
G = Generator(HERE.parent)
BEARING = G.module('bearing')
TABLE = {r['code']: r for r in read_csv(HERE / 'deep-groove/tables/sizes.csv')}

def support(harness, result, code):
    s = BEARING.from_row(TABLE[result['configuration']])
    s.code = ''.join(code.upper().split())
    return s

if __name__ == '__main__':
    h = Harness(HERE.parent, HERE/'deep-groove', 'deep-groove.sc', support, [],
                [('MR85', 'MF105ZZ'), ('6000ZZ', '6320ZZ')], [])
    main(h, 'iso.bearing.deep-groove', [])
