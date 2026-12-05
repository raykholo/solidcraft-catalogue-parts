"""Build catalogue pin families with the shared recipe and literal thread features."""
import json,shutil
from pathlib import Path
from .common import rows,parse,recipe,subst,INPUTS
from runtime.parametric.kit import build_model

def table_files(folder):
    package=Path(folder)/'parametric/model'
    (package/'tables').mkdir(parents=True,exist_ok=True)
    for f in (Path(folder)/'data').glob('*.csv'):shutil.copy(f,package/'tables'/f.name.replace('-', '_'))
    data=rows(folder)
    text=['format = "solidcraft-generator/2"',f'id = "{Path(folder).name}"',f'name = "MISUMI {Path(folder).name}"','license = "CC0-1.0"','model = "model.sc"','','[parameters]', 'raw = { type = "text", min = 1, max = 128, escape = "[A-Za-z0-9._ /-]" }','','[[template]]',"pattern = '{raw}'"]
    for key,r in data.items():text += ['',f'[rows."{key}"]','source = "MISUMI Economy catalogue 2025, S1"',f'page = "{r["page"]}"','status = "needs_review"']
    (package/'generator.toml').write_text('\n'.join(text)+'\n')
    return package

def build(folder,out=None):
    from runtime.parametric import kit
    folder=Path(folder);package=table_files(folder);data=rows(folder)
    first=next(iter(data));seed=data[first];shaft=seed['kind'].startswith('shaft')
    numeric=[k for k,v in seed.items() if isinstance(v,(int,float)) and k!='MA']
    numeric=list(dict.fromkeys(numeric+list(INPUTS)+['tip','mount_length','wrench_span','mount_mode']))
    def values(r):
        v={k:r.get(k,0) for k in numeric}
        v.update(L=r['lmin'],Y=max(r['Ymin'],17),E=r['E'] or 1,MA=float(str(r['MA']).split('|')[0]) if r['MA'] else 0,tip=r['N'],mount_mode=int('XN' in r['type']))
        if shaft:
            v['wrench_span']=v['Y'] if v['Y']<r['flat_threshold'] else r['flat_length']
            v['F']=r['Fmax'];v['mount_length']=r['Nmin'] if 'XN' in r['type'] else r['M']*1.5
        return v
    initial=values(max(data.values(),key=lambda r:r['D']));cmds=[]
    def add(cmd,**p):cmds.append({'command':cmd,'params':p})
    for k in numeric:add('parameters.add',name=k,expression=str(initial[k]),unit='mm')
    add('component.create',name='Pivot pin')
    sizes=sorted({float(x) for r in data.values() for key in ('M','MA') for x in str(r[key]).split('|') if float(x)>0})
    features=[];conditions=[]
    for group,cond in recipe(seed['kind'],sizes):
        converted=subst(group,{},True)
        if cond:
            # Thread face arguments must be literal points. Create each feature on
            # the seeded face; its stored reference follows configuration rebuilds.
            for command in converted:
                if command['command']=='solid.thread':
                    command['params']['face']=subst(group[converted.index(command)]['params']['face'],initial)
            name=converted[-1]['params']['name'];features.append(name);conditions.append((name,cond))
        cmds+=converted
        if cond:add('timeline.suppress',feature=features[-1],suppressed=True)
    configs=[]
    for key,r in data.items():
        v=values(r);cfg={'param:'+k:str(v[k]) for k in numeric}
        cfg.update({'suppress:'+name:v[cond[0]]!=cond[1] for name,cond in conditions})
        configs.append((key,cfg))
    def rules(ids):
        out=[]
        for i,(name,(p,val)) in enumerate(conditions):
            for on,op in [(True,'eq'),(False,'ne')]:
                out.append({'id':f'thread-{i}-{on}','name':name+str(on),'condition':{'type':'parameter','parameter':p,'operator':op,'expression':f'{val:g} mm'},'effect':{'type':'drive_suppression','feature':ids[name],'value':not on}})
        if shaft:
            for name,lo,hi in [('Y','Ymin','Ymax'),('F','Fmin','Fmax')]:
                out.append({'id':name+'-range','name':name+' catalogue range','condition':{'type':'always'},'effect':{'type':'parameter_range','parameter':name,'minimum':lo,'maximum':hi}})
            for side,op,expr in [('short','lt','Y'),('long','ge','flat_length')]:
                out.append({'id':'wrench-'+side,'name':'Wrench flat span '+side,'condition':{'type':'parameter','parameter':'Y','operator':op,'expression':'flat_threshold'},'effect':{'type':'drive_parameter','parameter':'wrench_span','expression':expr}})
            if 'screw' not in seed['kind']:
                for mode,expr in [(0,'M*1.5'),(1,'N')]:
                    out.append({'id':'mount-'+str(mode),'name':'Mounting thread length','condition':{'type':'parameter','parameter':'mount_mode','operator':'eq','expression':str(mode)+' mm'},'effect':{'type':'drive_parameter','parameter':'mount_length','expression':expr}})
        else:
            out.append({'id':'length-range','name':'Catalogue length range','condition':{'type':'always'},'effect':{'type':'parameter_range','parameter':'L','minimum':'lmin','maximum':'lmax'}})
        return out
    kit.build_model(package,'model.sc',cmds,numeric,features,configs,rules,first)
