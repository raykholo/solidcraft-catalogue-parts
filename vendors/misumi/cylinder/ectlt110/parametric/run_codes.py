from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric import kit as pk
def part_from_result(R,res,code):
    module = R.gen.module("cylinder")
    row = res["properties"]
    dimensions = {k: float(v) if k not in ('model','leads','powers','source','page','status') else v for k,v in module.D.items()}
    return module.Cylinder(row['part_number'], int(row['stroke']), int(row['lead']), row['motor'], dimensions, int(row['sensors']), row['direction'])
GEN=pk.Gen(gid="misumi.cylinder.ectlt110",sample="E-ECTLT110-10-S100-BC-RA0-P2000W-FA-C0",pkg=HERE/'package',model='cylinder.sc',part_from_result=part_from_result)
# Activate catalogue rows on a saved model: this also rebuilds dependent hole
# positions and suppression, rather than changing the envelope length alone.
a = GEN.sample
b = a.replace('-S100-', '-S50-')
c = a.replace('-S100-', '-S150-')
GEN.rebuilds = [(a, 'configuration', b, b), (b, 'configuration', c, c), (c, 'configuration', a, a)]
sensor=a[:-1]+'3'
GEN.rebuilds.extend([(a, 'configuration', sensor, sensor), (sensor, 'configuration', a, a)])
for direction in ('RC',):
    folded=a.replace('-BC-', '-'+direction+'-')
    GEN.rebuilds.extend([(a, 'configuration', folded, folded), (folded, 'configuration', a, a)])
if __name__=='__main__': pk.main(GEN)
