#!/usr/bin/env python3
"""Build one editable feature model and its cited configuration tables.

--package-only writes tables and the manifest without invoking SolidCraft.
All temporary files respect TMPDIR (the lane CI script sets it explicitly).
"""
import argparse
import importlib
import json
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
sys.path.insert(0,str(ROOT))
from runtime.parametric import kit as pk
from runtime.parametric.manifest import write_manifest
from runtime.table import read_csv
sh=importlib.import_module('vendors.misumi.ls.lead-screw.src.lead_screw')
geo=importlib.import_module('vendors.misumi.ls.lead-screw.src.geometry')
PKG=HERE/'ls-lead-screw'
DERIVED={'main_l':'L-main_x-right_inner*right_inner_l-right_outer*right_outer_l',
         'right_inner_x':'main_x+main_l','right_outer_x':'main_x+main_l+right_inner*right_inner_l',
         'key_x':'L-key_j-key_c'}
SAMPLE='C-MTSRX16-400-F20-V8-T40-G40-Q12-S30-E8'
SEEDS={
 'left_inner':SAMPLE,'left_outer':SAMPLE,'right_inner':SAMPLE,'right_outer':SAMPLE,
 'collar':'C-MTWK20-400-S50','flange':'C-MTSFRC16','square':'C-MTSCRC16',
 'flat':'C-MTSGRC16','bore':'C-MTSFRC16',
 'key':'C-MTSRD16-400-T20-Q12-S20-E8-C10-J5-B10',
 'key_round':'C-MTSRD16-400-T20-Q12-S20-E8-C10-J5-B10',
 'groove':'C-MTWK16-400-S50',
 **{f'h{i}':'C-MTSFRC16' for i in range(4)}}

def defaults(): return sh.parameters(sh.parse('C-MTSR16-400'))
def write_package():
    PKG.mkdir(parents=True,exist_ok=True)
    for name in ('shafts','nuts','nut_shapes','support','keyways','rules','types','appearance'):
        rs=read_csv(sh.DATA/(name+'.csv'))
        def key(r):
            if name=='nuts': return r['family']+'-'+r['d']
            return r[next(iter(r))]
        pk.write_csv(PKG/'tables'/f'{name}.csv',['key']+[k for k in rs[0] if k!='key'],
                     [[key(r)]+[v for k,v in r.items() if k!='key'] for r in rs])
    p=defaults()
    pk.write_csv(PKG/'tables/defaults.csv',['id']+list(p),[['model']+list(p.values())])
    lines=['format = "solidcraft-generator/2"','id = "ls-lead-screw"',
           'name = "MISUMI Economy lead screws and flanged nuts"','license = "CC0-1.0"',
           'model = "ls-lead-screw.sc"','','[parameters]','order_type = { type = "text", default = "C-MTSR" }','']
    for k in p:
        if k in DERIVED: continue
        lines.append(f'{k} = {{ type = "decimal", min = -2000, max = 2000 }}')
    lines += ['', '[[template]]',r"pattern = '{type}{d: int 0..99}\-{length: int 0..999999}[{opts: rest}]'",'',
              '[[template]]',r"pattern = '{nut}{d: int 0..99}'",'',
              '[[template]]',"pattern = '{raw}'",'',
              '[rows.model]','source = "MISUMI FA Economy catalogue 2025, S1 and S2 in sources.toml"',
              'page = "p.361-374; printed 03-064 to 03-077"','status = "verified"','']
    types=[r['type'] for r in read_csv(sh.DATA/'types.csv')]
    nuts=['C-MTS'+key+hand+'C' for key in sh.SHAPES for hand in ('R','L')]
    write_manifest(PKG/'generator.toml','\n'.join(lines),{
        'type':{'type':'choice','values':types},'nut':{'type':'choice','values':nuts},
        'raw':{'type':'text','min':1,'max':128,'escape':'[ -~]'}})

def build():
    p=defaults(); c=[]
    switches={s for s,_,_ in geo.plan() if s}
    for k,v in p.items():
        if k not in DERIVED:
            c.append({'command':'parameters.add','params':{'name':k,'expression':str(v),'unit':'' if k in switches else 'mm'}})
    for k,e in DERIVED.items():
        c.append({'command':'parameters.add','params':{'name':k,'expression':e,'unit':'mm'}})
    c.append({'command':'parameters.add','params':{'name':'order_type','expression':'C-MTSR','unit':'text'}})
    c.append({'command':'component.create','params':{'name':'Lead screw'}})
    created=[]; features=[]; active_switch=None
    for switch,command,params in geo.plan():
        if switch != active_switch:
            for nm,_ in reversed(created): c.append({'command':'timeline.suppress','params':{'feature':nm,'suppressed':True}})
            seed=sh.parameters(sh.parse(SEEDS[switch])) if switch else p
            c.append({'command':'parameters.change','params':{'changes':{k:str(v) for k,v in seed.items() if k not in DERIVED}}})
            for nm,sw in created:
                if seed[sw]: c.append({'command':'timeline.suppress','params':{'feature':nm,'suppressed':False}})
            active_switch=switch
        params=geo.transform(params,lambda e:e)
        c.append({'command':command,'params':params})
        if switch and command.startswith('solid.'):
            created.append((params['name'],switch)); features.append(params['name'])
    for nm,_ in reversed(created): c.append({'command':'timeline.suppress','params':{'feature':nm,'suppressed':True}})
    vals={f'param:{k}':str(v) for k,v in p.items() if k not in DERIVED}
    vals['param:order_type']='C-MTSR'
    vals.update({f'suppress:{nm}':not bool(p[sw]) for nm,sw in created})
    def rules(ids):
        out=[]
        for i,(nm,sw) in enumerate(created):
            for on in (True,False):
                out.append({'id':f'feature-{i}-{int(on)}','name':nm+(' on' if on else ' off'),
                  'condition':{'type':'parameter','parameter':sw,'operator':'eq','expression':str(int(on))},
                  'effect':{'type':'drive_suppression','feature':ids[nm],'value':not on}})
        for sw in sorted(switches):
            out.append({'id':'switch-'+sw,'name':sw+' boolean', 'condition':{'type':'always'},
                'effect':{'type':'allow_parameter_values','parameter':sw,'expressions':['0','1']}})
        out.append({'id':'positive-length','name':'Positive overall length','condition':{'type':'always'},
                    'effect':{'type':'parameter_range','parameter':'L','minimum':'1 mm','maximum':'1200 mm'}})
        return out
    pk.build_model(PKG,'ls-lead-screw.sc',c,[k for k in p if k not in DERIVED]+['order_type'],features,[('model',vals)],rules,'model')

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--package-only',action='store_true');a=ap.parse_args()
    write_package()
    if not a.package_only: build()
