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

GEN=pk.Gen(gid="misumi.stage.z-linear-ball",sample="E-ZSG25",pkg=HERE/"stage",model="stage.sc",part_from_result=part_from_result,
    extra_refusals=["E-ZSG99","E-ZSG25-BAD","E-ZSG25-A-CR"],rebuilds=[],probes={},blocked=[])
if __name__=="__main__":pk.main(GEN)
