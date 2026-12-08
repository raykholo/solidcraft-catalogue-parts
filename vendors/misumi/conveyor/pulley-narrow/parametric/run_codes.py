import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric import kit as pk
MATERIALS={'M1': 'Aluminum alloy, clear anodized', 'M2': 'General structural steel or carbon steel', 'M3': 'Stainless steel'}
def part_from_result(runner,result,code):
    return runner.gen.module('roller').Roller(result['properties']['part_number'],dict(runner.tables['sizes'][result['configuration']],material=MATERIALS[runner.tables['sizes'][result['configuration']]['material']],source='S1',page='11-073'))
GEN=pk.Gen(gid='misumi.conveyor.pulley-narrow',sample='E-HBPG15-P5-6',pkg=HERE/'roller',model='roller.sc',part_from_result=part_from_result)
def python_message(self, code):
    try:
        self.gen.module('roller').parse(code)
        return 'accepted'
    except ValueError as ex:
        return str(ex)
pk.Runner.python_message = python_message
if __name__=='__main__': pk.main(GEN)
