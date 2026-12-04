"""Every ordering row: Python/Rhai parity, insertion, spec checks and rebuild proof."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric import kit as pk
from runtime.registry import Generator
G=Generator(HERE.parent)
def part_from_result(R,res,code):
    row=dict(R.tables['sizes'][res['configuration']])
    for k,v in res['parameters'].items():
        if k in row: row[k]=float(str(v).split()[0])
    return G.module('part').Part(res['properties']['part_number'],row)
GEN=pk.Gen(gid=G.id,sample=G.manifest['preview_code'],pkg=HERE/HERE.parent.name,model=HERE.parent.name+'.sc',part_from_result=part_from_result)
if HERE.parent.name=='outer-ring-spacer':
    GEN.rebuilds=[('E-CLBS6-5','L','1.1 mm','E-CLBS6-1.1'),('E-CLBTM32A-5','L','99.9 mm','E-CLBTM32A-99.9')]
    GEN.probes={'length above row maximum':lambda res:[{'command':'parameters.change','params':{'name':'L','expression':'100.1 mm'}}]}
if __name__=='__main__':
    from runtime.parametric import harness
    class Proof(harness.Harness):
        # The model keeps catalogue body names, so no positional body remapping is needed.
        def spec_check(self,support,host_sc,out,body,tag):
            return self.pycheck.check(support,str(host_sc),str(out))
    def support_from(H,res,code):
        from runtime.parametric.harness import table_row
        return G.module('part').Part(res['properties']['part_number'],table_row(H.pkg,'sizes',res['configuration']))
    pairs=[('C-AN04', 'C-ANAW04'), ('C-ANAW04', 'C-FM17'), ('C-FM17', 'E-ELN10'), ('E-ELN10', 'E-ELNS50')]
    h=Proof(HERE.parent,GEN.pkg,GEN.model,support_from,[],pairs,[])
    harness.main(h,G.id,[])
