"""Python/Rhai ordering parity and geometry faithfulness proof."""
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric import kit as pk

def part_from_result(R,res,code):
    pr=res['properties']; d=dict(R.tables['units'][res['configuration'][:4]])
    return R.gen.module('housing').Unit(pr['part_number'],d,pr['precision'],pr['finish'],pr['bearing'])
GEN=pk.Gen(gid="hiwin.bk.support-unit",sample="BK12",pkg=HERE/'support-unit',model='support-unit.sc',part_from_result=part_from_result)
if __name__=='__main__': pk.main(GEN)
