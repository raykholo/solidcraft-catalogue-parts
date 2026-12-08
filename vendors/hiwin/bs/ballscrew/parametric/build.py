#!/usr/bin/env python3
"""Build FSW configuration model and catalogue-only resolver tables."""
import argparse,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
sys.path.insert(0,str(ROOT))
from runtime.parametric import kit as pk
from runtime.parametric.manifest import write_manifest
from vendors.hiwin.bs.ballscrew.src import housing as h
PKG=HERE/'fsw-ballscrew'
MODEL='fsw-ballscrew.sc'
COLUMNS=['d','D','L','F','T','E','X','Y','Z','S','body_reduction_min','length']


def write_package():
    rows=list(h.ROWS.values())
    pk.write_csv(PKG/'tables/nuts.csv',list(rows[0]),[[r[k] if r[k] is not None else '' for k in rows[0]] for r in rows])
    lines=['format = "solidcraft-generator/2"','id = "fsw-ballscrew"','name = "HIWIN FSW ballscrew"','license = "CC0-1.0"',f'model = "{MODEL}"','',
           '[parameters]','length = { type = "decimal", unit = "mm", min = 1, max = 1000000 }', 'deviation = { type = "decimal", min = 0, max = 1000000 }','', '[[template]]',"pattern = '{raw}'",'']
    for r in rows:
        lines += [f'[rows."{r["key"]}"]','source = "S1: HIWIN S99TE22-2009"',f'page = "{r["page"]}"','status = "needs_review"','']
    write_manifest(PKG/'generator.toml','\n'.join(lines),{'raw':{'type':'text','min':1,'max':128,'escape':'[ -~]'}})


def build():
    first=next(iter(h.ROWS.values()))
    cmds=[{'command':'parameters.add','params':{'name':k,'expression':str(first[k] if k!='length' else 300),'unit':'mm'}} for k in COLUMNS]
    cmds += [{'command':'parameters.add','params':{'name':'deviation','expression':'0.018','unit':''}}, {'command':'parameters.add','params':{'name':'nut_z','expression':'(length - L) / 2','unit':'mm'}}, {'command':'component.create','params':{'name':'Ballscrew'}}]
    cmds += h.geometry(first,'length','nut_z',symbolic=True)
    rows=[(r['key'],{'param:'+k:f'{r[k] if k!="length" else 300} mm' for k in COLUMNS} | {'param:deviation':'0.018'}) for r in h.ROWS.values()]
    # No declared edit rules substitute for the parser's unsupported-option checks.
    def rules(ids):
        return [{'id':'shaft-contains-nut','name':'Complete nut fits on shaft','condition':{'type':'parameter','parameter':'length','operator':'eq','expression':'length'},'effect':{'type':'parameter_range','parameter':'length','minimum':'L','maximum':'1000000 mm'}}]
    pk.build_model(PKG,MODEL,cmds,COLUMNS+['deviation'],[],rows,rules,first['key'])

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--package-only',action='store_true');a=p.parse_args()
    write_package()
    if not a.package_only: build()
