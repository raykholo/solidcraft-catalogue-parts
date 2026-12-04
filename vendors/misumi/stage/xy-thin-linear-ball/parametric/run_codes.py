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

GEN=pk.Gen(gid="misumi.stage.xy-thin-linear-ball",sample="E-XYSSG40",pkg=HERE/"stage",model="stage.sc",part_from_result=part_from_result,
    extra_refusals=["E-XYSSG99","E-XYSSG40-BAD","E-XYSSG40-A-CR"],rebuilds=[],probes={},blocked=[])
if __name__=="__main__":pk.main(GEN)
