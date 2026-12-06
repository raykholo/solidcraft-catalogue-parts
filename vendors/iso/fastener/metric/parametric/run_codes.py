#!/usr/bin/env python3
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[4]
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(HERE))
import pkgfiles
from runtime.parametric.harness import Harness,main,table_row
from runtime.parametric.native_parse import BLOCKED

def from_result(h,res,code):
 s=h.gen.module('fastener');r=table_row(HERE/'metric','configurations',res['configuration'])
 system,f,d=res['configuration'].split('-');d=float(d)
 # Reconstruct selection from the exported catalogue, without re-parsing code.
 from runtime.table import read_csv
 if f=='7089':
  row=next(r for r in read_csv(HERE/'metric/tables/washers.csv') if r['system']==system and float(r['d'])==d)
  row=dict(row,family=f,A=row['d2'],S=0,B=0)
 else:row=next(r for r in read_csv(HERE/'metric/tables/fasteners.csv') if r['system']==system and r['family']==f and float(r['d'])==d)
 return s.Part(code.strip().upper(),system,f,d,float(res['parameters']['L']),'',row)
if __name__=='__main__':
 h=Harness(HERE.parent,HERE/'metric','metric.sc',from_result,[],[('ISO 4762 M6x20','ISO 4762 M6x30')],[BLOCKED],check_module='check')
 main(h,'iso.fastener.metric',[BLOCKED])
