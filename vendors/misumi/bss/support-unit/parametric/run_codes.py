import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric.harness import Harness, main
from runtime.table import read_csv, num
def support_from(h,res,code):
    mod=h.gen.module("support")
    r=next(r for r in read_csv(h.pkg/"tables/dims.csv") if r["code"]==res["properties"]["part_number"])
    d={k:v if k in ("code","shape","source","page","status") else num(v) for k,v in r.items()}
    return mod.Support(res["properties"]["part_number"],d)
if __name__=="__main__":
    h=Harness(HERE.parent,HERE/"support-unit","support-unit.sc",support_from,[],
              [("C-TEK6","C-TBK25"),("C-TFK12","E-TLF20"),("E-TLF20","C-TFF6")],[])
    main(h,"misumi.bss.support-unit",[])
