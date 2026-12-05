"""Compare every code through Python and the independent native table resolver."""
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric import kit as pk
def part_from_result(R,res,code):
    part=res['properties']['part_number']
    return R.gen.module('housing').Bracket(part,dict(R.tables['brackets'][part]))
GEN=pk.Gen(gid='misumi.motor.stepper-bracket',sample='E-TBMD42-22',pkg=HERE/'stepper-bracket',model='stepper-bracket.sc',part_from_result=part_from_result,
    extra_refusals=['UNKNOWN','E-TSMP60-22','E-TBMD57-22'])
if __name__=='__main__':pk.main(GEN)
