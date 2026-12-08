"""Shared verdict harness including options outside the ordering code."""
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime import registry
from runtime.parametric import kit as pk

def part_from_result(R,res,code):
    return R.gen.module('gripper').Gripper(res['properties']['part_number'],dict(R.tables['models'][res['configuration']]),res['properties']['opened'])

class PoseRunner(pk.Runner):
    def __init__(self,g):
        super().__init__(g)
        original=self.gen.codes
        self.gen.codes=lambda: [registry.CodeLine(c.code+''.join(' '+k for k,v in c.opts.items() if v),c.valid,{},c.note) for c in original()]

    def python_message(self,code):
        try:
            self.gen.build(code)
            return 'accepted'
        except ValueError as exc:
            return str(exc)

GEN=pk.Gen(gid='misumi.gripper.brake-gripper',sample='E-ELGPPHS26-050-T1-L1',pkg=HERE/'brake-gripper',model='brake-gripper.sc',part_from_result=part_from_result,extra_refusals=[],rebuilds=[('E-ELGPPHS26-050-T1-L1', 'opening', '1', 'E-ELGPPHS26-050-T1-L1 OPEN'), ('E-ELGPPHS26-050-T1-L1 OPEN', 'opening', '0', 'E-ELGPPHS26-050-T1-L1')],probes={'opening outside its endpoint choices': lambda res: [{'command':'parameters.change','params':{'name':'opening','expression':'2'}},{'command':'inspect.measure','params':{}}]},blocked=[])
if __name__=='__main__':
    pk.Runner=PoseRunner
    pk.main(GEN)
