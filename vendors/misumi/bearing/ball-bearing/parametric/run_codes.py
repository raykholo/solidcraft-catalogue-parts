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
TABLE = {r['code']: r for r in read_csv(HERE / 'ball-bearing/tables/sizes.csv')}

def support(harness, result, code):
    return BEARING.from_row(TABLE[result['configuration']])

if __name__ == '__main__':
    h = Harness(HERE.parent, HERE/'ball-bearing', 'ball-bearing.sc', support, [],
                [('C-E682ZZ', 'C-EFL683ZZ'), ('C-E6000ZZ', 'E-POM6204AS')], [])
    main(h, 'misumi.bearing.ball-bearing', [])
