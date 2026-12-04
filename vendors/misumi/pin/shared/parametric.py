"""Native configuration model builder and independent resolver proof for pin families."""
from pathlib import Path
import json
from runtime.parametric import cli, measure, rhai, spec_check
from runtime.parametric.results import measurement, spec
from runtime import fieldtemplate
from . import pin
from .expressions import Expression, Functions, encode


def sample(row):
    """An interior/default code for a row, also used by the native model builder."""
    code=row['key']
    p=float(row['P']); band=None
    if row.get('radius_bands'):
        band=next(x.split(':') for x in row['radius_bands'].split(';') if float(x.split(':')[0])<=p<=float(x.split(':')[1]))
    for name in row['order'].split('|') if row['order'] else []:
        if name=='position':code+='-X';continue
        field='P' if name=='number' else 'L' if name=='length' else name
        v=float(row.get(field) or 0)
        if field=='R':
            v=float(band[4].split('|')[0]) if band else max(1,__import__('math').ceil(p/2)) if row['tip']=='cap' else 1
        if field=='E' and band:v=float(band[2])
        code+='-'+('' if name in ('number','length') else name)+f'{v:g}'
    return code


def build(directory):
    directory=Path(directory);cat=pin.Catalogue(directory)
    pkg=directory/'parametric'/'pin';pkg.mkdir(parents=True,exist_ok=True)
    groups={};selectors={};configs=[]
    option_rows=[]
    for row in cat.rows.values():
        options=row.get('M_values','').split('|') if 'M' in row['order'].split('|') and row.get('M_values') else [row['M']]
        option_rows.extend(dict(row,M=choice) for choice in options)
    for row in option_rows:
        s=cat.parse(sample(row))
        topology=(row['tip'],row['mount'],row['head'],row['shape'],s.M,s.C!=0,s.T!=0)
        selector=selectors.setdefault(topology,len(selectors))
        def grouping(part):
            applicable=part.L>0 and part.T==0 and part.D>0 and row['head']!='straight'
            return (selector,part.L!=0,applicable and part.D==part.P)
        default=grouping(s)
        seeds=[s]
        if row.get('L_min')=='0' and float(row.get('L_max') or 0)>0:
            seeds.append(pin.Pin(s.code,row,dict(s.values,L=float(row['L_step'])),directory))
        for seed in list(seeds):
            if seed.L<=0 or seed.T or not seed.D or row['head']=='straight':continue
            allowed=row.get('P_values')
            options=[float(x) for x in allowed.split('|')] if allowed else [float(row.get('P_min') or seed.P),float(row.get('P_max') or seed.P)]
            if seed.D>=min(options) and seed.D<=max(options):
                seeds.append(pin.Pin(s.code,row,dict(seed.values,P=seed.D),directory))
            if seed.D==seed.P:
                other=next((x for x in options if x!=seed.D),None)
                if other is not None:seeds.append(pin.Pin(s.code,row,dict(seed.values,P=other),directory))
        for seed in seeds:groups.setdefault(grouping(seed),seed)
        configs.append((row,s,default))
    first=configs[0][1]
    def unit(n):return 'deg' if n in ('A','notch_angle','flank_angle') else '' if n in ('fixing','thread_ratio') else 'mm'
    cmds=[{'command':'parameters.add','params':{'name':n,'expression':str(first.values[n]),'unit':unit(n)}} for n in pin.DIMENSIONS]
    cmds.append({'command':'parameters.add','params':{'name':'variant','expression':'0','unit':''}})
    features={};bodies={};original=pin.math
    for index,(group,seed) in enumerate(groups.items()):
        for n in pin.DIMENSIONS:
            cmds.append({'command':'parameters.change','params':{'name':n,'expression':str(seed.values[n])}})
        part=pin.Pin('Pin'+str(index),seed.row,{n:Expression(n,seed.values[n]) for n in pin.DIMENSIONS},directory)
        pin.math=Functions()
        try:geometry=pin.commands(part)
        finally:pin.math=original
        names=[]
        for serial,c in enumerate(geometry):
            if c['command'] in ('component.create','component.metadata.set','document.metadata.set'):continue
            if c['command']=='solid.thread':c['params']['face']=[float(x) for x in c['params']['face']]
            c=encode(c)
            if 'name' in c['params']:c['params']['name']+=' '+str(index)+' '+str(serial)
            cmds.append(c)
            if c['command'].startswith('solid.'):names.append(c['params']['name'])
        for name in names:cmds.append({'command':'timeline.suppress','params':{'feature':name,'suppressed':True}})
        features[group]=names;bodies[group]=part.code
    import tempfile
    with tempfile.TemporaryDirectory() as temp:
        stage=Path(temp)/'stage.sc'
        replies,err=cli(cmds,save=stage)
        if err:raise RuntimeError(err)
        ids={c['params']['name']:r['feature'] for c,r in zip(cmds,replies) if c['command'].startswith('solid.') and isinstance(r,dict) and r.get('feature') is not None}
        all_features=[name for names in features.values() for name in names]
        cfg=[{'command':'config.configure','params':{'params':list(pin.DIMENSIONS)+['variant'],'features':all_features}}]
        topology_rows=[];configured=set()
        for row,s,group in configs:
            values={'param:'+n:str(s.values[n]) for n in pin.DIMENSIONS}
            values['param:variant']=str(group[0])
            values.update({'suppress:'+name:name not in features[group] for name in all_features})
            if row['key'] not in configured:
                cfg.append({'command':'config.row','params':{'name':row['key'],'values':values}});configured.add(row['key'])
            topology_rows.append([row['key']+':'+f'{s.M:g}',group[0],row['source'],row['page'],row['status']])
        rules=[]
        for group,names in features.items():
            selector,positive,equal=group
            condition={'type':'all','conditions':[{'type':'parameter','parameter':'variant','operator':'eq','expression':str(selector)},
                {'type':'parameter','parameter':'L','operator':'gt' if positive else 'eq','expression':'0 mm'}]}
            seed=groups[group]
            if positive and not seed.T and seed.D and seed.row['head']!='straight':
                condition['conditions'].append({'type':'parameter','parameter':'P','operator':'eq' if equal else 'ne','expression':'D'})
            for name in names:
                for on in [True,False]:
                    rules.append({'id':name+str(on),'name':name+(' on' if on else ' off'),'condition':condition if on else {'type':'not','condition':condition},
                        'effect':{'type':'drive_suppression','feature':ids[name],'value':not on}})
        cfg += [{'command':'config.rule','params':{'rules':rules}},{'command':'config.activate','params':{'row':configs[0][0]['key']}}]
        _,err=cli(cfg,src=stage,save=pkg/'pin.sc')
        if err:raise RuntimeError(err)
    import csv
    with (pkg/'tables/topologies.csv').open('w') as f:
        writer=csv.writer(f,lineterminator='\n');writer.writerow(['key','variant','source','page','status']);writer.writerows(topology_rows)
    (pkg/'bodies.json').write_text(json.dumps({row['key']+':'+f'{s.M:g}':{str(int(g[1]))+':'+str(int(g[2])):body for g,body in bodies.items() if g[0]==group[0]} for row,s,group in configs},indent=2)+'\n')


def run(directory,out):
    directory=Path(directory);out=Path(out).resolve();out.mkdir(parents=True,exist_ok=True)
    cat=pin.Catalogue(directory);pkg=directory/'parametric'/'pin'
    templates=fieldtemplate.load(pkg); bodies=json.loads((pkg/'bodies.json').read_text())
    from . import check
    report={'generator':'misumi.pin.'+directory.name,'valid':[],'rejects':[],'rebuild':[],'blocked':[]}
    rebuilt=False
    for line in (directory/'codes.txt').read_text().splitlines():
        code=line.split('#')[0].strip()
        if not code:continue
        reject=code.startswith('!');code=code.lstrip('!')
        fields=templates.match(code)
        resolved=rhai(pkg,'resolve',fields[1]) if fields else {'ok':False,'message':'Expected a catalogue prefix, size and ordered dimension options'}
        if reject:
            try:cat.parse(code);msg=None
            except ValueError as ex:msg=str(ex)
            report['rejects'].append({'code':code,'python':msg,'parametric':None if resolved.get('ok') else resolved.get('message')});continue
        s=cat.parse(code);entry={'code':code}
        for mode in ('python','parametric'):
            path=out/(mode+'.sc')
            if mode=='python':_,err=cli(pin.commands(s),save=path);body=code;part=s
            else:
                if not resolved.get('ok'):entry[mode]={'error':resolved};continue
                res=resolved['value'];key=res['configuration']
                vals={n:float(res['parameters'][n].split()[0]) for n in pin.DIMENSIONS}
                positive=vals['L']>0
                equal=positive and vals['T']==0 and vals['D']>0 and cat.rows[key]['head']!='straight' and vals['D']==vals['P']
                body=bodies[key+':'+f"{vals['M']:g}"][str(int(positive))+':'+str(int(equal))]
                # Reconstruct dimensions from the independent resolver, not Python parse.
                part=pin.Pin(code,cat.rows[key],{n:float(v.split()[0]) for n,v in res['parameters'].items() if n in pin.DIMENSIONS},directory)
                wc=out/'working.sc'
                _,err=cli([{'command':'config.row','params':{'name':code,'from':key,'values':{'param:'+n:v for n,v in res['parameters'].items()}}}],src=pkg/'pin.sc',save=wc)
                if not err:
                    _,err=cli([{'command':'component.insert_design','params':{'path':str(wc),'configuration':code,'name':code}},
                        {'command':'document.metadata.set','params':{'values':{'part_number':code,'description':part.description}}}],save=path)
            if err:entry[mode]={'error':err};continue
            entry[mode]=measurement(measure(path,out,mode));entry['spec_'+mode]=spec(spec_check(check,part,path,out,body,code))
        report['valid'].append(entry)
        if not rebuilt and 'L' in s.row['order'].split('|') and s.row.get('L_max'):
            target=s.L+float(s.row['L_step'])
            if target<=float(s.row['L_max']) and resolved.get('ok'):
                tokens=code.split('-'); at=s.row['order'].split('|').index('L')+2
                tokens[at]='L'+f'{target:g}';newcode='-'.join(tokens)
                other=cat.parse(newcode);direct=out/'direct.sc';changed=out/'changed.sc'
                _,err=cli(pin.commands(other),save=direct)
                direct_measure={'error':err} if err else measurement(measure(direct,out,'direct'))
                wc=out/'working.sc'
                _,err=cli([{'command':'config.activate','params':{'row':code}},
                    {'command':'parameters.change','params':{'name':'L','expression':str(target)+' mm'}}],src=wc,save=changed)
                changed_measure={'error':err} if err else measurement(measure(changed,out,'changed'))
                report['rebuild'].append({'label':code+' -> '+newcode,'direct':direct_measure,'changed':changed_measure})
                rebuilt=True
    (out/'faithfulness.json').write_text(json.dumps(report,indent=2)+'\n')
