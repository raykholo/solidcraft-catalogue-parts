import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric import kit as pk
def part_from_result(r,res,code):
    return r.gen.module('conveyor').parse(code)
GEN=pk.Gen(gid='misumi.conveyor.timing-belt-dual-built-in-70',sample='E-CVGTE-200-2000-60-SCM-25-H-G',pkg=HERE/'conveyor',model='conveyor.sc',part_from_result=part_from_result,free_param='length',free_value='1500 mm',rebuilds=[('E-CVGTE-200-2000-60-SCM-25-H-G','length','1500 mm','E-CVGTE-200-1500-60-SCM-25-H-G')])
if __name__=='__main__': pk.main(GEN)
