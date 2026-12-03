"""Every declared code through real Rhai and SolidCraft, with no relaxed verdicts."""
from pathlib import Path
from types import SimpleNamespace
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric import kit as pk

class Runner(pk.Runner):
    def python_message(self,code):
        try:self.gen.module('build').parse(code);return 'accepted'
        except ValueError as ex:return str(ex)
    def spec_check(self,part,host_sc,out,body):
        # Bodies in a suppressed section retain their section prefix. Component
        # metadata uses the inserted occurrence name, rather than a body name.
        rows=self.gen.module('check').check(part,str(host_sc),str(out))
        return {'rows':len(rows.rows),'failed':[r[1] for r in rows.rows if not r[0]]}

def part_from_result(R,res,code):
    pr=res['properties'];d=dict(R.tables['dimensions'][str(pr['key'])])
    length=pr['length']
    import math
    holes=max(2,math.ceil((length-d['E_threshold'])/d['P'])+2)
    return SimpleNamespace(code=pr['part_number'],description=pr['description'],d=d,length=length,holes=holes,
        end=(length-(holes-1)*d['P'])/2,body_prefix=str(pr['key'])+' ')

GEN=pk.Gen(gid="misumi.lg.miniature-wide-guide", sample="E-GMLGW9-100",pkg=HERE/'miniature-guide',model='guide.sc',part_from_result=part_from_result,
    rebuilds=[("E-GMLGW9-100",'length','200 mm',"E-GMLGW9-200")],free_param='length',free_value='200 mm',
    probes={'length above catalogue maximum':lambda res:[{'command':'parameters.change','params':{'name':'length','expression':'901 mm'}}]},
    blocked=[{'what':'free parameter values on an inserted link','needs':'needs #23175 (our draft, being finished)'}])

if __name__=='__main__':pk.main(GEN,runner=Runner)
