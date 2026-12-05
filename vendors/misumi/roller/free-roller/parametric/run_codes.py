#!/usr/bin/env python3
from pathlib import Path
import sys,json
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric.harness import main
from vendors.misumi.roller.parametric_support import RollerHarness
from runtime.table import read_csv,num
from vendors.misumi.roller.support import Part
from vendors.misumi.roller.parametric_support import configurations


def part_from_result(h,result,code):
    # Reconstruct dimensions from the Rhai result and exported table, independently
    # of the Python parser. User override expressions are evaluated by the host.
    from runtime.expr import evaluate,Ctx
    rows=read_csv(h.pkg/'tables/configs.csv')
    r=next(row for row in rows if row['key']==result['configuration'])
    present=set(r['dimension_names'].split('|'))
    d={k:num(v) for k,v in r.items() if k in present}
    d['mount_xs']=json.loads(r.get('mount_xs','[]'))
    for name,value in result['parameters'].items():
        if name in present:d[name]=evaluate(str(value),Ctx(d))
    return Part(code,r,d,HERE.parent)

if __name__=='__main__':
    # Exercise a saved configuration switch between two different catalogue rows.
    configs=configurations(HERE.parent)
    rebuild=[(configs[0][1].code,configs[-1][1].code)] if len(configs)>1 else []
    h=RollerHarness(HERE.parent,HERE/HERE.parent.name,HERE.parent.name+'.sc',part_from_result,[],rebuild,[])
    main(h,'misumi.roller.'+HERE.parent.name,[])
