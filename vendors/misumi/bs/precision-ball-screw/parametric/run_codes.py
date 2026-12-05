"""Standard parametric kit proof over every code and length rebuild."""
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric import kit as pk

def part_from_result(R,res,code):
    p=res['properties'];r=R.tables['sizes'][p['key']]
    s=R.gen.module('screw').Screw(code,p['length'],r,p['reverse'])
    s.model_code=res['configuration']
    return s

GEN=pk.Gen(gid="misumi.bs.precision-ball-screw",sample="C-KBS1204-150",pkg=HERE/'screw',model='screw.sc',part_from_result=part_from_result,
    free_param='L',free_value='200 mm')
from runtime.table import read_csv
for r in read_csv(HERE.parent/'data/sizes.csv'):
    base=f"{r['type']}{int(r['size']):02}{int(r['lead']):02}"
    low=int(r['lmin']);high=int(r['lmax'])
    GEN.rebuilds.append((f'{base}-{low}','L',f'{high} mm',f'{base}-{high}'))
    GEN.rebuilds.append((f'{base}-{high}','L',f'{low} mm',f'{base}-{low}'))
if __name__=='__main__':pk.main(GEN)
