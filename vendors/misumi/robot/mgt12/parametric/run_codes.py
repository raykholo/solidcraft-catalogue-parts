import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric import kit as pk
def part_from_result(R,res,code):
    d=dict(R.tables['sizes'][res['properties']['key']]); d.update({k:v for k,v in R.tables['appearance'][res['properties']['key']].items() if k not in ('source','page','status')})
    return R.gen.module('robot').Robot(res['properties']['part_number'],{k:float(v) for k,v in d.items() if k not in ('key','source','page','status')})
GEN=pk.Gen(primary_body="Body",gid='misumi.robot.mgt12',sample='E-MGT12-L10-100-BC-P40-C',pkg=HERE/'actuator',model='actuator.sc',part_from_result=part_from_result)
if __name__=='__main__': pk.main(GEN)
