"""Configuration models and Rhai preparation for the MISUMI roller families."""
from __future__ import annotations
import csv,json,re
from pathlib import Path
from runtime import registry
from runtime.parametric import kit
from vendors.misumi.roller import support as S


def sample(row,family):
    if family=='placon-roller':return row['key']+'-999'
    if family in ('free-roller','sprocket-roller'):
        stem,t,d=row['key'].rsplit('-',2);return f'{stem}-430-{t}-{d}'
    return row['key']


def configurations(folder):
    """One row per catalogue selection; variable lengths are parameter overrides."""
    folder=Path(folder);out=[]
    for row in S.table(folder).values():
        part=S.parse(folder,sample(row,folder.name))
        commands,_=S.commands(part,True)
        geom=[c for c in commands if c['command'] not in ('component.create','component.metadata.set','document.metadata.set')]
        # Literal thread face selectors and topology are retained per variant.
        signature=json.dumps(geom,sort_keys=True)
        out.append((row,part,geom,signature))
    return out


def prepare(folder,pkg=None):
    folder=Path(folder);pkg=Path(pkg) if pkg else folder/'parametric'/folder.name;pkg.mkdir(parents=True,exist_ok=True)
    (pkg/'tables').mkdir(exist_ok=True)
    configs=configurations(folder);groups={};rows=[]
    numbers=set()
    for row,part,geom,sig in configs:
        if sig not in groups:groups[sig]=(f'g{len(groups)}',geom)
        gid=groups[sig][0]
        flat={k:v for k,v in part.d.items() if isinstance(v,(int,float))}
        numbers.update(flat)
        rows.append(dict(key=row['key'],type=row['type'],kind=row['kind'],source=row['source'],page=row['page'],status=row['status'],topology=gid,material=row['material'],SP_text=row['SP_text'],SH_text=row['SH_text'],mode=part.d.get('mode',''),shape=part.d.get('shape',''),mount_xs=json.dumps(part.d.get('mount_xs',[])),dimension_names='|'.join(part.d),**flat))
    # Optional alterations use the same geometry and numeric override columns.
    numbers.update(('left','right','ML','MR','SP','SH','variant'))
    names=sorted(numbers)
    header=['key','type','kind','source','page','status','topology','material','SP_text','SH_text','mode','shape','mount_xs','dimension_names']+names
    with (pkg/'tables/configs.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=header,lineterminator='\n');w.writeheader()
        for r in rows:
            for n in names:r.setdefault(n,0)
            r['left']=r.get('end',0);r['right']=r.get('end',0);r['variant']=int(r['topology'][1:])
            w.writerow(r)
    with (pkg/'tables/appearance.csv').open('w') as f:
        f.write((folder/'data/appearance.csv').read_text())
    head=f'''format = "solidcraft-generator/2"
id = "{folder.name}"
name = "MISUMI Economy {folder.name}"
license = "CC0-1.0"
model = "{folder.name}.sc"
[parameters]
raw = {{ type = "text", min = 1, max = 128, escape = "[A-Za-z0-9.-]" }}
[[template]]
pattern = '{{raw}}'
'''
    for row in rows:
        head+=f'\n[rows."{row["key"]}"]\nsource = "{row["source"]}"\npage = "{row["page"]}"\nstatus = "needs_review"\nnote = "Nominal catalogue configuration; appearance details are excluded from dimension checks"\n'
    (pkg/'generator.toml').write_text(head)
    script=(Path(__file__).parent/'resolver.rhai').read_text().replace('__FAMILY__',folder.name)
    (pkg/'generator.rhai').write_text(script)
    return pkg,configs,groups,rows,names


def rename(obj,names,prefix):
    if isinstance(obj,dict):return {k:rename(v,names,prefix) for k,v in obj.items()}
    if isinstance(obj,list):return [rename(v,names,prefix) for v in obj]
    return prefix+obj if isinstance(obj,str) and obj in names else obj


def build(folder,pkg=None):
    folder=Path(folder);pkg,configs,groups,rows,numbers=prepare(folder,pkg)
    dims={k:1 for k in numbers};dims.update({k:v for k,v in configs[0][1].d.items() if isinstance(v,(int,float))})
    ap=S.appearance(folder);cmds=[dict(command='component.create',params={'name':'Part'})]
    unitless={'count','holes','teeth','sprockets','brackets','variant','ML','MR','SP','SH'}
    for name,value in dims.items():
        cmds.append(dict(command='parameters.add',params=dict(name=name,expression=str(value),unit='' if name in unitless else 'mm')))
    for name,value in ap.items():cmds.append(dict(command='parameters.add',params=dict(name='app_'+name,expression=str(value),unit='mm')))
    features=[];by_group={};conditions={}
    for gid,geom in groups.values():
        names={c['params']['name'] for c in geom if c['params'].get('name')}
        names.update(c['params']['body_name'] for c in geom if c['params'].get('body_name'))
        g=rename(geom,names,gid+' ');feats=[]
        representative=next(part for row,part,unused,sig in configs if groups[sig][0]==gid)
        changes={n:str(representative.d.get(n,1)) for n in numbers}
        changes['variant']=gid[1:]
        cmds.append(dict(command='parameters.change',params={'changes':changes}))
        for c in g:
            condition=c.pop('_when',None)
            c.pop('_role',None)
            cmds.append(c)
            if c['command'].startswith('solid.'):
                name=c['params']['name'];feats.append(name)
                if condition:conditions[name]=(gid,condition)
        # Keep variants suppressed between construction stages.
        for name in reversed(feats):cmds.append(dict(command='timeline.suppress',params=dict(feature=name,suppressed=True)))
        features+=feats;by_group[gid]=feats
    config_rows=[]
    for row in rows:
        vals={'param:'+n:str(row[n]) for n in numbers}
        from runtime.expr import evaluate,Ctx
        vals.update({'suppress:'+f:f not in by_group[row['topology']] for f in features})
        for f,(gid,(parameter,op,expr)) in conditions.items():
            active=gid==row['topology'] and row[parameter]>=evaluate(expr,Ctx(row))
            vals['suppress:'+f]=not active
        config_rows.append((row['key'],vals))
    def rules(ids):
        out=[]
        for index,(f,(gid,(parameter,op,expr))) in enumerate(conditions.items()):
            cond={'type':'all','conditions':[
                {'type':'parameter','parameter':'variant','operator':'eq','expression':gid[1:]},
                {'type':'parameter','parameter':parameter,'operator':op,'expression':expr}]}
            for value in (False,True):
                out.append({'id':f'optional-{index}-{value}','name':f+' '+str(value),
                    'condition':{'type':'not','condition':cond} if value else cond,
                    'effect':{'type':'drive_suppression','feature':ids[f],'value':value}})
        if folder.name in ('placon-roller','free-roller','sprocket-roller'):
            out.append({'id':'catalogue-length','name':'Catalogue length range','condition':{'type':'always'},
                'effect':{'type':'parameter_range','parameter':'length','minimum':'min_length','maximum':'max_length'}})
        if folder.name=='roller-carrier':
            for gid,geom in groups.values():
                row,part,unused,sig=next(item for item in configs if groups[item[3]][0]==gid)
                if row['kind']!='wide':continue
                condition={'type':'parameter','parameter':'variant','operator':'eq','expression':gid[1:]}
                out.append({'id':gid+'-pitch','name':gid+' catalogue pitch','condition':condition,
                    'effect':{'type':'allow_parameter_values','parameter':'pitch','expressions':[str(n) for n in part.d['pitch_choices']]}})
                out.append({'id':gid+'-length','name':gid+' catalogue length','condition':condition,
                    'effect':{'type':'drive_parameter','parameter':'length','expression':'count * pitch - end_trim'}})
        return out
    kit.build_model(pkg,folder.name+'.sc',cmds,numbers,features,config_rows,rules,rows[0]['key'])
    return pkg


from runtime.parametric.harness import Harness


class RollerHarness(Harness):
    """Use a configuration-row copy so older hosts need no insert-time overrides."""
    def insert(self,code,res,out,tag):
        from runtime.parametric import cli
        out=Path(out);copy=out/(tag+'.model.sc');host=out/(tag+'.host.sc')
        values={'param:'+name:value for name,value in res['parameters'].items()}
        _,error=cli([{'command':'config.row','params':{'name':'Instance','from':res['configuration'],'values':values}}],src=self.model,save=copy)
        if error:return None,'config.row: '+str(error)
        props=res['properties'];name=props['part_number']
        _,error=cli([
            {'command':'component.insert_design','params':{'path':str(copy),'configuration':'Instance','name':name}},
            {'command':'component.metadata.set','params':{'component':name,'part_number':name,'description':props['description'],'material':props['material']}},
            {'command':'document.metadata.set','params':{'values':{'part_number':name,'description':props['description']}}}],save=host)
        return (None,'insert_design: '+str(error)) if error else (host,None)
