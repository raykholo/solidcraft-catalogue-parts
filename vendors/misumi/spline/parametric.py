"""Native expression model and package source for all ball spline end families."""
from pathlib import Path
import csv
import json
from runtime.parametric import kit
from runtime.parametric.manifest import write_manifest
from vendors.misumi.spline import common

MODEL='ball-spline.sc'
def suffix(n):
    return '' if n in UNITLESS else ' deg' if n=='hole_angle' else ' mm'
def unit(n):
    return '' if n in UNITLESS else 'deg' if n=='hole_angle' else 'mm'
COLUMNS=['D','d','D1','L1','D2','H','pcd','X','Y','Z','L','M','N','P','F','Q','E','B','nuts','tap_factor','plated','rowno','hole_angle','hole_count']
UNITLESS={'nuts','tap_factor','plated','rowno','hole_count'}


def sample(row, rules):
    """A safe reference point for building each configuration, read from its row."""
    k=row['kind']; b=common.Spline(row['type']+str(row['D']),row,300,rules=rules)
    if k in ('one-tapped','both-tapped'): b.M=int(str(row['threads']).split('|')[0])
    if k=='both-tapped': b.N=b.M
    if 'stepped' in k or 'threaded' in k:
        b.P=int(str(row['steps']).split('|')[-1]); b.F=30
        if k=='both-stepped': b.Q=b.P;b.E=30
        if 'threaded' in k:
            b.M=min(int(v) for v in str(row['external']).split('|') if int(v)<=b.P);b.B=10
            if k=='threaded-tapped':b.N=int(str(row['threads']).split('|')[0])
    return b


def write_package(folder, pkg=None):
    folder=Path(folder); pkg=Path(pkg) if pkg else folder/'parametric/ball-spline';pkg.mkdir(parents=True,exist_ok=True)
    rows,rules=common.tables(folder/'data')
    for name in ('sizes','rules'):
        src=list(csv.DictReader((folder/f'data/{name}.csv').open()))
        header=list(src[0]);key=lambda r:r['type']+r['D'] if name=='sizes' else r['name']
        kit.write_csv(pkg/f'tables/{name}.csv',['key']+header,[[key(r)]+[r[h] for h in header] for r in src])
    lines=['format = "solidcraft-generator/2"',f'id = "{folder.name}-misumi"',
           'name = "MISUMI Economy ball spline envelope"','license = "CC0-1.0"',f'model = "{MODEL}"','[parameters]']
    for n in COLUMNS:
        lines.append(f'{n} = {{ type = "decimal", min = 0, max = 2000'+('' if n in UNITLESS else ', unit = "deg"' if n=='hole_angle' else ', unit = "mm"')+' }')
    lines += ['[[template]]',"pattern = '{raw}'"]
    for r in rows:
        lines += [f'[rows."{r["type"]}{r["D"]}"]',f'source = "{r["source"]}: MISUMI Economy catalogue 2025"',f'page = "{r["page"]}"','status = "verified"']
    write_manifest(pkg/'generator.toml','\n'.join(lines)+'\n',{'raw':{'type':'text','min':1,'max':128,'escape':'[ -~]'}})
    (pkg/'generator.rhai').write_text((Path(__file__).parent/'resolver.rhai').read_text())


def build(folder, pkg=None):
    folder=Path(folder);pkg=Path(pkg) if pkg else folder/'parametric/ball-spline'
    rows,rules=common.tables(folder/'data');kind=rows[0]['kind']
    # Start from a round flange row so the alternate profile is nondegenerate.
    first=sample(rows[-1],rules);p=first.values();p['nuts']=2;p['plated']=0;p['rowno']=len(rows)
    cmds=[];features=[]
    def add(c,**kw):cmds.append(dict(command=c,params=kw))
    for n in COLUMNS:
        add('parameters.add',name=n,expression=str(p[n])+suffix(n),unit=unit(n))
    # Create each nut alternative separately and suppress it immediately. The
    # unsuppressed shaft is the only common body during model construction.
    geom=common.geometry(p,kind,True,nut_shapes=[(i,f) for i in (1,2) for f in (False,True)])
    pending=[]
    for c in geom:
        name=c['params'].get('name')
        if c['command']=='sketch.create' and pending:
            add('timeline.suppress',features=pending,suppressed=True)
            pending=[]
        cmds.append(c)
        if name and name.startswith('Nut') and (c['command']=='sketch.create' or c['command'].startswith('solid.')):
            features.append(name);pending.append(name)
    if pending: add('timeline.suppress',features=pending,suppressed=True)
    # Per-designation features preserve coarse thread semantics on hosts without
    # computed text designations. Only the selected M/N feature is active.
    for label,column,select in [('Left','M','threads'),('Right','N','threads'),('External','M','external')]:
        if label=='Left' and kind not in ('one-tapped','both-tapped'):continue
        if label=='Right' and kind not in ('both-tapped','threaded-tapped'):continue
        if label=='External' and 'threaded' not in kind:continue
        choices=sorted({int(v) for r in rows for v in str(r[select]).split('|') if v})
        for m in choices:
            name=f'{label} M{m}';features.append(name)
            reference=next(sample(r,rules) for r in rows if str(m) in str(r[select]).split('|'))
            v=reference.values();v[column]=m;v['rowno']=rows.index(reference.row)+1
            add('parameters.change',changes={n:str(v[n])+suffix(n) for n in COLUMNS})
            if label=='External':
                add('solid.thread',face=[first.B/2,m/2,0],designation=f'M{m}',extent='length',length='B',**{'from':[0,m/2,0]},name=name)
            else:
                add('solid.hole',position=[0 if label=='Left' else 'L',0,0],thread=f'M{m}',depth=f'tap_factor*{column}',targets=['Shaft'],name=name)
            add('timeline.suppress',feature=name,suppressed=True)
    def active(feature,p):
        if feature.startswith('Nut'):
            i=int(feature[3]);flange='Round' in feature
            return i<=p['nuts'] and flange==bool(p['D2'])
        label,designation=feature.split(' ')
        return p['M' if label in ('Left','External') else 'N']==int(designation[1:])
    cfg=[]
    for index,r in enumerate(rows,1):
        v=sample(r,rules).values();v['rowno']=index
        vals={'param:'+n:str(v[n])+suffix(n) for n in COLUMNS}
        vals.update({'suppress:'+f:not active(f,v) for f in features})
        cfg.append((r['type']+str(r['D']),vals))
    def limits(ids):
        result=[]
        def condition(n,op,x):return dict(type='parameter',parameter=n,operator=op,expression=str(x))
        for f in features:
            if f.startswith('Nut'):
                i=int(f[3]);want='gt' if 'Round' in f else 'eq'
                cond=dict(type='all',conditions=[condition('nuts','ge',i),condition('D2',want,0)])
            else:
                label,m=f.split(' ');cond=condition('N' if label=='Right' else 'M','eq',m[1:])
            for on in (True,False):
                result.append(dict(id=f'{len(result)}',name=f'{f}: active selection' if on else f'{f}: inactive selection',
                                   condition=cond if on else dict(type='not',condition=cond),
                                   effect=dict(type='drive_suppression',feature=ids[f],value=not on)))
        for n in ('hole_count','hole_angle'):
            result.append(dict(id=n+'-fixed',name=n+' from catalogue',condition={'type':'always'},effect=dict(type='allow_parameter_values',parameter=n,expressions=[str(rules[n])+suffix(n)])))
        result.append(dict(id='nuts-values',name='nuts: one or two',condition={'type':'always'},effect=dict(type='allow_parameter_values',parameter='nuts',expressions=['1','2'])))
        for index,r in enumerate(rows,1):
            cond=condition('rowno','eq',index)
            def require(n,effect):
                result.append(dict(id=f'row-{index}-{n}',name=f'{n}: {r["source"]} {r["page"]} catalogue row',condition=cond,effect=effect))
            for n in ('D','d','D1','L1','D2','H','pcd','X','Y','Z'):
                require(n,dict(type='allow_parameter_values',parameter=n,expressions=[str(r[n])+' mm']))
            require('L',dict(type='parameter_range',parameter='L',minimum=f'max({r["lmin"]} mm, F+E+nuts*L1)',maximum=str(r['lmax'])+' mm'))
            for n in ('M','N','P','Q'):
                selection=r['steps'] if n in ('P','Q') else r['external'] if n=='M' and 'threaded' in kind else r['threads']
                used=(n=='M' and kind in ('one-tapped','both-tapped','threaded','threaded-tapped') or n=='N' and kind in ('both-tapped','threaded-tapped') or n=='P' and ('stepped' in kind or 'threaded' in kind) or n=='Q' and kind=='both-stepped')
                choices=str(selection).split('|') if used else ['0']
                require(n,dict(type='allow_parameter_values',parameter=n,expressions=[v+' mm' for v in choices]))
        if 'stepped' in kind or 'threaded' in kind:
            for diameter,length in [('P','F')]+([('Q','E')] if kind=='both-stepped' else []):
                minimum=rules['threaded_step_min'] if 'threaded' in kind else rules['step_min']
                for special in (True,False):
                    result.append(dict(id=length+str(special),name=length+' catalogue step range',condition=condition(diameter,'eq' if special else 'ne',str(rules['special_diameter'])+' mm'),effect=dict(type='parameter_range',parameter=length,minimum=str(minimum)+' mm',maximum=str(rules['special_length_max'])+' mm' if special else diameter+'*'+str(rules['step_length_factor']))))
        if 'threaded' in kind:
            result.append(dict(id='M-max',name='M <= P',condition={'type':'always'},effect=dict(type='parameter_range',parameter='M',minimum='0 mm',maximum='P')))
            for special in (True,False):
                maximum=str(rules['special_length_max'])+' mm' if special else 'M*'+str(rules['step_length_factor'])
                result.append(dict(id='B'+str(special),name='B catalogue range and F >= B+2',condition=condition('M','eq' if special else 'ne',str(rules['special_diameter'])+' mm'),effect=dict(type='parameter_range',parameter='B',minimum=str(rules['thread_length_min'])+' mm',maximum=f'min({maximum}, F-{rules["shoulder_margin"]} mm)')))

        return result
    kit.build_model(pkg,MODEL,cmds,COLUMNS,features,cfg,limits,cfg[0][0])
