from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric import kit as pk
def part_from_result(R,res,code):
    code=res["properties"]["part_number"]
    return R.gen.module("actuator").Actuator(code,dict(R.tables["dimensions"][code]))
GEN=pk.Gen(gid="misumi.actuator.ksc86",sample="C-KSC8610-B1-340-F0",pkg=HERE/"ksc86",model="ksc86.sc",part_from_result=part_from_result)
if __name__=="__main__":pk.main(GEN)
