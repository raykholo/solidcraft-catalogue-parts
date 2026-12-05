#!/usr/bin/env python3
"""Every catalogue code through independent Rhai resolution and native insertion."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric.harness import Harness, main, table_row, with_description
GEN = HERE.parent
PKG = HERE / 'position-indicator'

def support_from(h,res,code):
    p=res['properties']
    mod=h.gen.module('indicator')
    return with_description(mod.Indicator,p['description'],code=p['part_number'],row=table_row(PKG,'sizes',p['type_name']),bore=p['bore'],pitch=p['pitch'],sleeve=p['sleeve'])

if __name__=='__main__':
    h=Harness(GEN,PKG,'position-indicator.sc',support_from,[],[
        ('E-DPNR1','E-DPTR5-CSE6'),('E-DPTR5-CSE6','E-DSNL2-14'),
        ('E-DSNL2-14','E-DPML3-CSE12'),('E-DPML3-CSE12','E-DPNR1')],[])
    main(h,'misumi.indicator.position-indicator',[])
