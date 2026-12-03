"""Compare independently resolved table configurations with Python builds."""
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric import kit as pk
def part_from_result(runner,res,code):
    pr=res["properties"]
    d=dict(runner.tables["configurations"][pr["configuration"]])
    d.update(B=pr["B"],L=pr["L"],drive_x=pr["drive_x"],key=code)
    return runner.gen.module("conveyor").Conveyor(code,d)
GEN=pk.Gen(gid="misumi.conveyor.backlit-center",sample='E-CVBTN-100-1000-90-100-25-SCM-25-K9-G-H',pkg=HERE/"package",model="conveyor.sc",part_from_result=part_from_result)
if __name__=="__main__":pk.main(GEN)
