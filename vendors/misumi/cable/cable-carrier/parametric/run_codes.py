import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from vendors.misumi.cable.carrier import parse, table
from runtime.parametric.harness import Harness, main
F=HERE.parent
keys=list(table(F))
rebuild=[(keys[0]+'-10',keys[-1]+'-10'),(keys[-1]+'-10',keys[0]+'-10')]
h=Harness(F,HERE/F.name,F.name+".sc",lambda h,res,code:parse(code,F),[],rebuild,{})
main(h,"misumi.cable."+F.name, {})
