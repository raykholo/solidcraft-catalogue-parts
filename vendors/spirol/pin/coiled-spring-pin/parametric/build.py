#!/usr/bin/env python3
"""Build one parametric revolve and all catalogue configurations on a worker."""
import argparse,csv,shutil,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(HERE.parent/'src'))
import pin
from runtime.parametric.process import run_build as run
from runtime.sc import CLI
from runtime.parametric import limit_rules
PKG=HERE/'coiled-spring-pin'

def build(out=None):
    if out is None:
        out = ROOT / '.lane' / 'spirol-parametric'
    out.mkdir(parents=True,exist_ok=True)
    work=out/'build-work';work.mkdir(exist_ok=True)
    pkg=out/'coiled-spring-pin';pkg.mkdir(exist_ok=True)
    first=next(pin.all_parts())
    cmds=pin.commands(first,parametric=True)
    cmds.insert(0,{'command':'parameters.add','params':{'name':'rowno','expression':'0','unit':''}})
    params=['rowno','od','tip','chamfer','length','finish_index']
    cmds.append({'command':'config.configure','params':{'params':params,'features':[]}})
    rules=[];rowmeta=[];configs=[]
    for key,row in pin.SIZES.items():
        lengths=[r for r in pin.LENGTHS.values() if r['size_key']==key]
        materials=['316'] if row['duty']=='316' else sorted(set(''.join(r['materials'] for r in lengths)))
        for material in materials:
            ls=[r for r in lengths if material in r['materials']]
            b=pin.selection(key,ls[0]['length'],material,'' if material=='316' else 'K')
            name=key+'-'+material;i=len(configs)
            configs.append(dict(key=name,size_key=key,material=material,source='S1',page=row['page'],status='needs_review'))
            values={n:str(v) for n,v in pin.model_parameters(b).items()};values['rowno']=str(i)
            cmds.append({'command':'config.row','params':{'name':name,'values':{'param:'+n:v for n,v in values.items()}}})
            condition={'type':'parameter','parameter':'rowno','operator':'eq','expression':str(i)}
            def rule(suffix,param,expressions):
                rules.append({'id':suffix+'-'+str(i),'name':'Catalogue '+suffix+' S1 '+row['page']+' '+name,
                    'condition':condition,'effect':{'type':'allow_parameter_values','parameter':param,'expressions':expressions}})
            rule('length','length',[str(float(r['length'])*b.factor)+' mm' for r in ls])
            finish_values=[]
            if material=='316': finish_values=['-1']
            else:
                for finish in pin.FINISHES:
                    try: part=pin.selection(key,ls[0]['length'],material,finish)
                    except pin.CodeError: continue
                    finish_values.append(pin.FINISHES[finish]['index'])
            rule('finish','finish_index',finish_values)
            # Lock the tabulated envelope dimensions to the selected material row.
            for dim in ['od','tip','chamfer']:
                rule(dim,dim,[values[dim]+' mm'])
            rowmeta.append(f'\n[rows."{name}"]\nsource = "S1"\npage = "{row["page"]}"\nstatus = "needs_review"\n')
    cmds.extend([{'command':'config.rule','params':{'rules':limit_rules(rules)}},
                 {'command':'config.activate','params':{'row':first.row['key']+'-'+first.material_code}}])
    run(cmds,save=work/'configured.sc',workdir=work,detailed=True)
    # Resolve the helper at build time, as other staged builders do, so command
    # capture can replace the SolidCraft step along with run().
    from runtime.parametric.process import drop_default
    drop_default(work/'configured.sc',pkg/'coiled-spring-pin.sc',work,CLI)
    for name in ['generator.toml','generator.rhai']: shutil.copy(PKG/name,pkg/name)
    with (pkg/'generator.toml').open('a') as f:f.write(''.join(rowmeta))
    shutil.copytree(HERE.parent/'data',pkg/'tables',dirs_exist_ok=True)
    with (pkg/'tables/configurations.csv').open('w') as f:
        w=csv.DictWriter(f,list(configs[0]));w.writeheader();w.writerows(configs)
    return pkg

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True)
    build(ap.parse_args().out)
