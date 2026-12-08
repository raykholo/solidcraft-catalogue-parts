#!/usr/bin/env python3
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric.harness import Harness,main,table_row

def support_from(h,res,code):
 p=res['properties'];g=h.gen.module('gear')
 return g.Gear(code.strip().upper(),p['type_name'],{k:format(v,'g') if isinstance(v,(int,float)) else str(v) for k,v in table_row(h.pkg,'sizes',res['configuration']).items()},p['shape'],p['bore'],p['keyed'],p['tapped'],p['material'],p['surface'])
if __name__=='__main__':
 h=Harness(HERE.parent,HERE/'spur-gear','spur-gear.sc',support_from,[],[('E-GEAHB1.0-12-10-K-6','E-GEAHB2.5-80-25-B-25'),('E-GEAHB2.5-80-25-B-25','E-GEAHB1.5-12-15-A-6')],[])
 main(h,'misumi.gear.spur-gear',[])
