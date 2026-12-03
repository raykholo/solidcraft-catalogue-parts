import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric import kit as pk
def part_from_result(R,res,code):
    d=dict(R.tables["dimensions"][str(res["properties"]["stroke"])])
    return R.gen.module("robot").Robot(code,d)
GEN=pk.Gen(gid="misumi.robot.mche5",sample="E-MCHE5-L10-50-BC-P10-C",pkg=HERE/"robot",model="robot.sc",part_from_result=part_from_result,extra_refusals=[],rebuilds=[('E-MCHE5-L10-50-BC-P10-C', 'length', '266 mm', 'E-MCHE5-L10-100-BC-P10-C'), ('E-MCHE5-L10-100-BC-P10-C', 'length', '216 mm', 'E-MCHE5-L10-50-BC-P10-C')],probes={},free_param="length",free_value="100 mm",blocked=[])
if __name__=="__main__": pk.main(GEN)
