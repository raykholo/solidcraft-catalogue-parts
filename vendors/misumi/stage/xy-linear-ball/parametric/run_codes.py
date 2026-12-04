"""Strict Python/configuration parity, reconstructed independently from tables."""
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric import kit as pk

def part_from_result(R,res,code):
    pr=res["properties"]
    row=dict(R.tables["stages"][pr["base_code"]])
    holes=[h for h in R.tables["holes"].values() if h["code"]==pr["base_code"]]
    option=R.tables["alterations"][pr["option"]]
    return R.gen.module("stage").from_row(pr["part_number"],row,holes,option)

GEN=pk.Gen(gid="misumi.stage.xy-linear-ball",sample="E-XYSG25",pkg=HERE/"stage",model="stage.sc",part_from_result=part_from_result,
    extra_refusals=["E-XYSG99","E-XYSG25-BAD","E-XYSG25-A-CR"],rebuilds=[],probes={},blocked=[])
if __name__=="__main__":pk.main(GEN)
