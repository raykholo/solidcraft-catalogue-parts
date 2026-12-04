#!/usr/bin/env python3
"""Strict Python / real-Rhai / inserted-model proof for all listed codes."""
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(HERE))
from runtime import registry
from runtime.parametric.harness import Harness,main,table_row
from runtime.parametric.native_parse import BLOCKED
import pkgfiles
GEN=HERE.parent;PKG=HERE/'camcar-metric'


def from_result(h,res,code):
    # Reconstruct check inputs from the selected package tables, not Python parse.
    s=h.gen.module('screw');r=table_row(PKG,'configurations',res['configuration'])
    family=r['family'];d=float(r['d']);l=float(r['length'])
    row=table_row(PKG,family,format(d,'g'));thread=table_row(PKG,'threads',format(d,'g'))
    # CSV tables are loaded as source strings by the Python checker.
    row={k:('' if v is None else str(v)) for k,v in row.items()}
    thread={k:('' if v is None else str(v)) for k,v in thread.items()}
    grips=[g for g in __import__('runtime.table',fromlist=['read_csv']).read_csv(PKG/'tables/body-grip.csv')
           if g['family']==family and float(g['d'])==d and float(g['length'])<=l]
    g=max(grips,key=lambda g:float(g['length'])) if grips else None
    if g and l>max(float(x['length']) for x in grips):
        ref=table_row(PKG,'thread-lengths',format(d,'g'))
        # Above the last *catalogue* row only, use the printed reference lengths.
        allg=[x for x in __import__('runtime.table',fromlist=['read_csv']).read_csv(PKG/'tables/body-grip.csv') if x['family']==family and float(x['d'])==d]
        if l>max(float(x['length']) for x in allg):
            g=dict(g,LG_max=str(l-float(ref['LT_min'])),LB_min=str(l-float(ref['LTT_max'])),page=ref['page'])
    return s.Screw(code.strip().upper(),family,d,l,r['drive'],'' if r['point']=='none' else r['point'],row,thread,g,float(r['tl_spec']),float(r['engagement']))

if __name__=='__main__':
    import os,tempfile
    scratch=ROOT/'.lane/tmp';scratch.mkdir(parents=True,exist_ok=True)
    os.environ['TMPDIR']=str(scratch);tempfile.tempdir=str(scratch)
    g=registry.Generator(GEN)
    aliases=[pkgfiles.alias(b) for b in pkgfiles.module().all_parts() if b.L==min(pkgfiles.module().LENGTHS[b.family])]
    sweep=[b.canonical for b in pkgfiles.module().all_parts()]
    h=Harness(GEN,PKG,'camcar-metric.sc',from_result,[],
        [('CC-socket-head-M6x20-HEX','CC-button-head-M4x12-TORXPLUS'),
         ('CC-set-M6x8-HEX-I','CC-set-M6x8-HEX-III')],[BLOCKED],extra_valid=sweep+aliases)
    main(h,g.id,[BLOCKED])
