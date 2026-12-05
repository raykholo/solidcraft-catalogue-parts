import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric import kit as pk

def part_from_result(R,res,code):
 pr=res['properties'];d=dict(R.tables['dimensions'][pr['size']])
 return R.gen.module('build').Guide(code,d,pr['length'],pr['holes'],pr['end'],pr['block_only'])
GEN=pk.Gen(gid='misumi.lg.linear-guide-standard-low',sample='E-ELGH15B',pkg=HERE/'guide',model='guide.sc',part_from_result=part_from_result)
if __name__=='__main__':pk.main(GEN)
