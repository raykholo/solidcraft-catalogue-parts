"""Run the unchanged shared Python/parametric faithfulness proof."""
import sys
from fractions import Fraction
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parents[4]))
from runtime import registry
from runtime.parametric.harness import Harness, main, with_description
G=registry.Generator(HERE.parent); sh=G.module('screw')

def support_from(h,res,code):
    p=res['properties']
    return with_description(sh.Screw,p['description'],code=code.strip().upper(),size=p['size'],series=p['series'],length=Fraction(str(p['length'])),drive=p['drive'],mat=p['mat'],zinc=p['zinc'])

if __name__=='__main__':
    number='#6' if not sh.SHOULDER else '1/4'
    extra=[f'{number} x 0.75 Hex {sh.PRODUCT}, Alloy Steel',f'{number} x 0.75 TORX PLUS Drive {sh.PRODUCT}, Alloy Steel']
    if not sh.SHOULDER:extra+=['#6 x 0.75 TORX PLUS Drive Socket Head Cap Screw, Alloy Steel Zinc Plated','1-1/4-12 x 2 Hex Socket Head Cap Screw, Alloy Steel']
    rebuild=[('CS:1/4:UNC:3/4:HEX:ALLOY','CS:3/4:UNC:3/4:IP:ALLOY')] if sh.SHOULDER else [('CC:N6:UNC:3/4:HEX:ALLOY','CC:1-1/4:UNF:2:HEX:ALLOY'),('CC:1-1/4:UNF:2:HEX:ALLOY','CC:1/4:UNC:4:IP:ALLOY')]
    h=Harness(G.dir,HERE/'socket-screw','socket-screw.sc',support_from,[],rebuild,[],extra_valid=extra)
    main(h,G.id,[])
