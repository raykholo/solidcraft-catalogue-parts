#!/usr/bin/env python3
"""Independent Rhai resolution -> configuration insertion -> exact generic verdict inputs."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric import kit as pk
from vendors.hiwin.ag.guideway.src.catalogue import MatchedSet

def part_from_result(r,res,code):
    p=res['properties'];v=res['parameters']
    return MatchedSet(p['part_number'],p['model'],1,p['x_mount'],float(v['x_length'].split()[0]),
                      p['y_mount'],float(v['y_length'].split()[0]),p['preload'],'P',p['rails'])

GEN=pk.Gen(gid='hiwin.ag.guideway',sample='AG25C1R220/R220ZAPI',pkg=HERE/'ag-guideway',model='ag-guideway.sc',
           part_from_result=part_from_result,
           rebuilds=[('AG25C1R220/R220ZAPI','x_length','280 mm','AG25C1R280/R220ZAPI'),
                     ('AG30H1R280/T440ZBPI','y_length','600 mm','AG30H1R280/T600ZBPI')])
if __name__=='__main__':pk.main(GEN)
