import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric import kit as pk
def part_from_result(R,res,code):
    part=res['properties']['part_number']
    return R.gen.module('motor').Motor(part,dict(R.tables['motors'][part]))
GEN=pk.Gen(gid='misumi.motor.stepper',sample='C-35STM01',pkg=HERE/'stepper',model='stepper.sc',part_from_result=part_from_result)
if __name__=='__main__':pk.main(GEN)
