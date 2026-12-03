import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric import kit as pk

def part_from_result(r,res,code):
    key=res['properties']['part_number']
    return r.gen.module('support').Support(key,dict(r.tables['sizes'][key]))
GEN=pk.Gen(gid='misumi.ls.round-support-unit',sample='C-MRWZ12',pkg=HERE/'round-support-unit',model='round-support-unit.sc',part_from_result=part_from_result)
if __name__=='__main__': pk.main(GEN)
