from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric import kit as pk
def part_from_result(R,res,code):
    return R.gen.module("cylinder").parse(res["properties"]["part_number"])
GEN=pk.Gen(gid="misumi.cylinder.ectlt110",sample="E-ECTLT110-10-S100-BC-RA0-P2000W-FA-C0",pkg=HERE/'package',model='cylinder.sc',part_from_result=part_from_result)
if __name__=='__main__': pk.main(GEN)
