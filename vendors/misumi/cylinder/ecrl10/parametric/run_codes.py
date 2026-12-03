from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric import kit as pk
def part_from_result(R,res,code):
    return R.gen.module("cylinder").parse(res["properties"]["part_number"])
GEN=pk.Gen(gid="misumi.cylinder.ecrl10",sample="E-ECRL10-10-S100-BC-P750W-C0",pkg=HERE/'package',model='cylinder.sc',part_from_result=part_from_result)
if __name__=='__main__': pk.main(GEN)
