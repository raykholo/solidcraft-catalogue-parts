"""Compare the actual Python and parametric solids through the shared verdict harness."""
import sys
from decimal import Decimal
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4]))
from runtime.parametric import kit as pk

def part_from_result(runner, result, code):
    p = result['properties']; row = runner.tables['types'][p['type']]
    return runner.gen.module('belt').Belt(p['part_number'], p['type'], int(p['width']), Decimal(str(p['length'])), float(row['thickness']), row['material'])

GEN = pk.Gen(gid='misumi.conveyor.flat-belt-electronic', sample='CFBEB-20-0.8', pkg=HERE/'belt', model='belt.sc', part_from_result=part_from_result,
    rebuilds=[('CFBEB-20-0.8','width','30 mm','CFBEB-30-0.8'), ('CFBEB-20-0.8','inner','1000 mm','CFBEB-20-1')], free_param='width',free_value='30 mm')
if __name__ == '__main__': pk.main(GEN)
