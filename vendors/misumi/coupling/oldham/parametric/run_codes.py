"""Measure every declared code in both forms and check the catalogue dimensions."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric import kit as pk
class Runner(pk.Runner):
    def python_message(self,code):
        try:self.gen.build(code);return 'accepted'
        except ValueError as e:return str(e)
def part_from_result(r,res,code):
    entry=r.tables['codes'][res['configuration']]
    # Exact source row is copied into the package's sizes table.
    prefix=res['configuration'] if r.gen.dir.name=='keyless-bushing' else res['configuration'].rsplit('-',2)[0]
    row={k: str(v) if v is not None else '' for k,v in r.tables['sizes'][prefix].items()}
    return r.gen.module('coupling').Part(code,row,float(entry['left']),float(entry['right']))
GEN=pk.Gen(gid='misumi.coupling.oldham',sample='E-LMPOC16L29-4-4',pkg=HERE/'model',model='model.sc',part_from_result=part_from_result,
    rebuilds=[('E-LMPOC16L29-4-4', 'catalogue parameters', {'right': '5.0', 'midbore': '5.0', 'offset_right': '5.25'}, 'E-LMPOC16L29-4-5')])
if __name__=='__main__':
    pk.Runner=Runner
    pk.main(GEN)
