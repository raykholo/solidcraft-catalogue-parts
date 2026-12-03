import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric import kit as pk
def part_from_result(R,res,code):
    d=dict(R.tables["dimensions"][str(res["properties"]["stroke"])])
    return R.gen.module("robot").Robot(code,d)
GEN=pk.Gen(gid="misumi.robot.mthe22",sample="E-MTHE22-L10-100-BC-P75-C",pkg=HERE/"robot",model="robot.sc",part_from_result=part_from_result,extra_refusals=[],rebuilds=[('E-MTHE22-L10-100-BC-P75-C', 'length', '570 mm', 'E-MTHE22-L10-150-BC-P75-C'), ('E-MTHE22-L10-150-BC-P75-C', 'length', '520 mm', 'E-MTHE22-L10-100-BC-P75-C')],probes={},free_param="length",free_value="100 mm",blocked=[])
if __name__=="__main__": pk.main(GEN)
