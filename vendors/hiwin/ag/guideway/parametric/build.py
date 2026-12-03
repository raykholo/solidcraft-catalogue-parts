#!/usr/bin/env python3
"""Write tables; optionally build one crossed-rail configuration model (no straight-guideway model)."""
from pathlib import Path
import argparse, copy, sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
sys.path.insert(0,str(ROOT))
from runtime.parametric import kit as pk
from vendors.hiwin.ag.guideway.src import catalogue as cat, build
PKG=HERE/'ag-guideway'
MODEL='ag-guideway.sc'

def write_package():
    import shutil
    (PKG/'tables').mkdir(parents=True,exist_ok=True)
    for name in ('blocks','rails','tapped'):
        shutil.copyfile(HERE.parent/'data'/f'{name}.csv',PKG/'tables'/f'{name}.csv')
    text=(HERE/'package.toml.head').read_text()
    for model in cat.BLOCKS:
        for x in 'RT':
            for y in 'RT':
                text+=f'\n[rows."{model}-{x}{y}"]\nsource = "S1"\npage = "43,203,204,209,210"\nstatus = "needs_review"\n'
    (PKG/'generator.toml').write_text(text)


def model_commands():
    seed=cat.parse('AG25H1R220/R220ZAPI')
    used=('H','H1','L1','WR','HR','d','D','h','P','B','C','C1','C4','l')
    dims={k:seed.block[k] for k in used}
    dims.update(Es=cat.RAILS['25']['Es'],hT=cat.TAPPED['25']['hT'],x_length=220,y_length=220)
    cmds=[dict(command='component.create',params=dict(name='AG'))]
    for key,val in dims.items():
        cmds.append(dict(command='parameters.add',params=dict(name=key,expression=f'{val} mm',unit='mm')))
    for key,value in [('preload_index',0),('rail_count',1)]:
        cmds.append(dict(command='parameters.add',params=dict(name=key,expression=str(value),unit='')))
    base=build.commands(seed,False,True)
    # Retain the two rail boxes and the block/channel solids. Hole variants get their own suppression columns.
    structural=[c for c in base if c['command'] in ('solid.box',)]
    cmds+=structural
    variants={}
    for axis in ('X','Y'):
        for mount in 'RT':
            for size in (('25',) if mount=='R' else ('20','25','30')):
                s=cat.parse(f'AG{size}H1{mount}'+('280' if size=='30' else '220')+'/'+mount+('280' if size=='30' else '220')+'ZAPI')
                stream=build.commands(s,False,True)
                start=next(i for i,c in enumerate(stream) if c['command']=='sketch.create' and c['params']['name']=='Rail '+axis+' hole')
                end=next(i for i in range(start,len(stream)) if stream[i]['command']=='solid.pattern.rectangular')
                tag=axis+mount+size
                group=copy.deepcopy(stream[start:end+1])
                feature_names=[]
                for c in group:
                    p=c['params']
                    for key in ('name','sketch'):
                        if key in p:p[key]+=' '+tag
                    if 'features' in p:p['features']=[x+' '+tag for x in p['features']]
                    if c['command'].startswith('solid.'):feature_names.append(p['name'])
                cmds+=group
                cmds += [dict(command='timeline.suppress',params=dict(feature=n,suppressed=True)) for n in reversed(feature_names)]
                variants[tag]=feature_names
    for size in ('20','25'):
        s=cat.parse(f'AG{size}H1R220/R220ZAPI')
        stream=build.commands(s,False,True)
        start=next(i for i,c in enumerate(stream) if c['command']=='sketch.create' and c['params']['name'].startswith('Block '))
        group=copy.deepcopy(stream[start:])
        for c in group:
            p=c['params']
            for key in ('name','sketch'):
                if key in p:p[key]+=' '+size
        for c in group:
            cmds.append(c)
            if c['command']=='solid.hole':
                cmds.append(dict(command='timeline.suppress',params=dict(feature=c['params']['name'],suppressed=True)))
        variants['block'+size]=[c['params']['name'] for c in group if c['command'].startswith('solid.')]
        cmds += [dict(command='timeline.suppress',params=dict(feature=n,suppressed=True)) for n in variants['block'+size]]
    rows=[]
    all_features=[n for names in variants.values() for n in names]
    for model,b in cat.BLOCKS.items():
        size=model[2:4]
        for xm in 'RT':
            for ym in 'RT':
                vals={f'param:{k}':f'{v} mm' for k,v in b.items() if k in dims and v is not None}
                vals.update({'param:Es':f'{cat.RAILS[size]["Es"]} mm','param:hT':f'{cat.TAPPED[size]["hT"]} mm',
                             'param:x_length':'280 mm' if size=='30' else '220 mm',
                             'param:y_length':'280 mm' if size=='30' else '220 mm'})
                chosen=set(variants['X'+xm+('25' if xm=='R' else size)]+variants['Y'+ym+('25' if ym=='R' else size)])
                chosen.update(n for n in variants['block'+('20' if size=='20' else '25')] if model.endswith('H') or ' inner ' not in n)
                vals.update({'suppress:'+name:name not in chosen for name in all_features})
                rows.append((model+'-'+xm+ym,vals))
    return cmds,list(dims)+['preload_index','rail_count'],all_features,rows

def rules(ids):
    out=[]
    for axis in ('x_length','y_length'):
        for size in ('20','30'):
            rail=cat.RAILS[size]
            lengths=range(int(rail['min_length']),int(rail['max_length'])+1)
            allowed=[f'{n} mm' for n in lengths if (n-2*rail['Es']) % rail['P']==0]
            out.append(dict(id=axis+'-pitch-'+size,name=axis+' standard end distance',
                            condition=dict(type='parameter',parameter='P',operator='eq',expression=f'{rail["P"]} mm'),
                            effect=dict(type='allow_parameter_values',parameter=axis,expressions=allowed)))
    for name,maximum in [('preload_index',2),('rail_count',4)]:
        minimum=0 if name=='preload_index' else 1
        out.append(dict(id=name+'-range',name=name+' values',condition=dict(type='always'),
                        effect=dict(type='allow_parameter_values',parameter=name,expressions=[str(n) for n in range(minimum,maximum+1)])))
    return out

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--package-only',action='store_true');a=ap.parse_args()
    write_package()
    if not a.package_only:
        cmds,cols,features,rows=model_commands()
        pk.build_model(PKG,MODEL,cmds,cols,features,rows,rules,rows[0][0])
