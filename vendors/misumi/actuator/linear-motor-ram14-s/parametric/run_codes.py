import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric import kit as pk
def part_from_result(R,res,code):
    mod=R.gen.module("actuator")
    d={**R.tables["dimensions"]["main"],**R.tables["appearance"]["main"],**R.tables["strokes"][str(res['configuration'])]}
    return mod.Actuator(res['properties']['part_number'],d)
GEN=pk.Gen(gid="misumi.actuator."+HERE.parent.name,sample=(HERE.parent/"codes.txt").read_text().splitlines()[0],pkg=HERE/HERE.parent.name,model=HERE.parent.name+".sc",part_from_result=part_from_result)
if __name__=='__main__': pk.main(GEN)
