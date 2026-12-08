import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric import kit as pk
def part_from_result(runner,result,code):
    return runner.gen.module('roller').parse(code)
GEN=pk.Gen(gid='misumi.conveyor.idler-wide',sample='E-ROFAWT30-8-L110-H0.3',pkg=HERE/'roller',model='roller.sc',part_from_result=part_from_result,rebuilds=[('E-ROFAWT30-8-L110-H0.3','L','120 mm','E-ROFAWT30-8-L120-H0.3')],free_param='L',free_value='120 mm')
if __name__=='__main__': pk.main(GEN)
