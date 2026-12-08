import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric import kit as pk
def part_from_result(runner,result,code):
    return runner.gen.module('roller').Roller(result['properties']['part_number'],runner.tables['sizes'][result['configuration']])
GEN=pk.Gen(gid='misumi.conveyor.idler-medium',sample='C-ROFAC40-10-L30-H0.8',pkg=HERE/'roller',model='roller.sc',part_from_result=part_from_result,rebuilds=[('C-ROFAC40-10-L30-H0.8','L','40 mm','C-ROFAC40-10-L40-H0.8')],free_param='L',free_value='40 mm')
if __name__=='__main__': pk.main(GEN)
