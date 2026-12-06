import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric import kit as pk
from runtime.registry import Generator
G=Generator(HERE.parent)
def part_from_result(runner,res,code):
    row=dict(runner.tables['sizes'][res['configuration']]);row.pop('key',None);row.pop('description',None)
    return G.module('plate').Plate(res['properties']['part_number'],row)
GEN=pk.Gen(gid=G.id,sample=G.manifest['preview_code'],pkg=HERE/'package',model='stop-plate.sc',part_from_result=part_from_result,extra_refusals=[],rebuilds=[],probes={},blocked=[])
if __name__=='__main__':pk.main(GEN)
