from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric import kit as pk
def part_from_result(R,res,code):
    code=res["properties"]["part_number"]
    return R.gen.module("actuator").Actuator(code,dict(R.tables["dimensions"][code]))
GEN=pk.Gen(gid="misumi.actuator.ksc40",sample="C-KSC4001-B1-100-F0",pkg=HERE/"ksc40",model="ksc40.sc",part_from_result=part_from_result)
if __name__=="__main__":pk.main(GEN)
