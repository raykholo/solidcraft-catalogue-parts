"""Additive export description shared only by the MISUMI Economy roller families."""
import re,json
from runtime.package_export import table
from vendors.misumi.roller.parametric_support import prepare
from vendors.misumi.roller import support as S


def describe(gen):
    pkg,configs,groups,rows,numbers=prepare(gen.dir)
    columns={k:'text' for k in ('key','type','kind','source','page','status','topology','material','SP_text','SH_text','mode','shape','mount_xs','dimension_names')}
    columns.update({k:'number' for k in ('min_length','max_length') if k in numbers});header=list(columns)
    tabs={'configs':table(columns,['key'],header,[[r.get(k,0) for k in header] for r in rows])}
    ap=S.appearance(gen.dir)
    tabs['appearance']=table({'name':'text','value':'number','source':'text','page':'text','status':'text'},['name'],['name','value','source','page','status'],[[k,v,configs[0][0]['source'],configs[0][0]['page'],'approximate'] for k,v in ap.items()])
    numeric_lookup={}
    for index in range(0,len(numbers),32):
        chunk=numbers[index:index+32];name='dimensions_'+str(index//32)
        cols={'key':'text','source':'text','page':'text','status':'text',**{n:'number' for n in chunk}}
        hdr=list(cols);tabs[name]=table(cols,['key'],hdr,[[r.get(k,0) for k in hdr] for r in rows])
        numeric_lookup.update({n:name for n in chunk})
    family=gen.dir.name;dynamic=family in ('placon-roller','free-roller','sprocket-roller')
    defaults={};rules=[]
    if family in ('free-roller','sprocket-roller'):
        stems=sorted({r['key'].rsplit('-',2)[0] for r in rows})
        tokens=[{'field':'selection','enum':stems},{'lit':'-'},{'field':'length_input','int':{'min':1,'max':4000}},
            {'lit':'-'},{'field':'wall','decimal':{'min':1,'max':3,'step':.5}},
            {'lit':'-'},{'field':'shaft','int':{'min':1,'max':100}}]
        for letter,name in [('F','left_input'),('T','right_input')]:
            tokens.append({'optional':[{'lit':'-'+letter},{'field':name,'int':{'min':10,'max':1000}}],'default':{name:0}})
        options=['ML','MR'] if family=='free-roller' else ['SP','SH']
        tokens.append({'flags':{'field':'options','options':[{'code':'-'+x,'value':x} for x in options],'max':2}})
        defaults['lookup_key']='concat(selection, "-", wall, "-", shaft)'
    elif family=='placon-roller':
        tokens=[{'field':'selection','enum':[r['key'] for r in rows]},{'lit':'-'},{'field':'length_input','int':{'min':999,'max':4000}}]
        defaults['lookup_key']='selection'
    else:
        tokens=[{'field':'selection','enum':[r['key'] for r in rows]}];defaults['lookup_key']='selection'
    variables=[{'name':'code','expr':'code_in'}]
    for n in numbers:
        expression=numeric_lookup[n]+'.'+n
        if n=='length' and dynamic:expression='length_input'
        if family in ('free-roller','sprocket-roller'):
            if n in ('left','right'):expression=f'{n}_input > 0 ? {n}_input : {numeric_lookup[n]}.{n}'
            if n in ('ML','MR','SP','SH'):expression=f'in("{n}", options) ? 1 : 0'
        variables.append({'name':n,'expr':expression})
    for n in ap:
        defaults['key_'+n]='"'+n+'"'
    lookups=[{'table':'configs','as':'cfg','key':{'key':'lookup_key'},'missing':S.REFUSAL}]
    lookups += [{'table':name,'as':name,'key':{'key':'lookup_key'},'missing':S.REFUSAL} for name in sorted(set(numeric_lookup.values()))]
    lookups += [{'table':'appearance','as':'appearance_'+n,'key':{'name':'key_'+n}} for n in ap]
    variables += [{'name':'app_'+n,'expr':'appearance_'+n+'.value'} for n in ap]
    variables.append({'name':'mat','expr':'concat(cfg.material, SP == 1 ? cfg.SP_text : \"\", SH == 1 ? cfg.SH_text : \"\")'})
    variables.append({'name':'desc','expr':'concat("MISUMI Economy ", code, ". Catalogue nominal geometry; balls, internals and undimensioned details (appearance, approximate).")'})
    if dynamic:rules.append({'when':'length < cfg.min_length || length > cfg.max_length','refuse':S.REFUSAL})
    if family in ('free-roller','sprocket-roller'):
        rules.append({'when':'left_input > 6 * d || right_input > 6 * d','refuse':S.REFUSAL})
        if family=='free-roller':
            rules.append({'when':'cfg.mode != "B" && (left_input > 0 || right_input > 0)','refuse':S.REFUSAL})
            rules.append({'when':'cfg.mode == "C" && len(options) > 0','refuse':S.REFUSAL})
        else:
            stainless=sorted({r['type'] for r in rows if r['type'].endswith('SS')})
            wrong=' && '.join('cfg.type != "'+t+'"' for t in stainless)
            rules.append({'when':'SH == 1 && ('+wrong+')','refuse':S.REFUSAL})
    numeric=set(numbers)|{'app_'+n for n in ap}
    from runtime.expr import refs,ExprError
    def template(obj):
        if isinstance(obj,dict):return {k:(v if k in ('axis','extent','name','body_name','targets','designation','operation','type','thread') else template(v)) for k,v in obj.items()}
        if isinstance(obj,list):return [template(v) for v in obj]
        if isinstance(obj,str):
            try:
                names=refs(obj)
                if names and all(n[0] in numeric or n[0].startswith('call:') for n in names):return '${'+obj+'}'
            except ExprError:pass
        return obj
    # Merge identical operations across topology variants, retaining all ordering
    # constraints. This keeps the v1 description within its unchanged step limit.
    operations={};edges={};owners={}
    for sig,(gid,geom) in groups.items():
        prior=None
        for c in geom:
            key=json.dumps(c,sort_keys=True)
            operations.setdefault(key,c);edges.setdefault(key,set());owners.setdefault(key,[]).append(gid)
            if prior is not None and prior!=key:edges[prior].add(key)
            prior=key
    incoming={k:0 for k in operations}
    for children in edges.values():
        for child in children:incoming[child]+=1
    rank={k:i for i,k in enumerate(operations)}
    ready=[k for k in operations if incoming[k]==0];ordered=[]
    while ready:
        key=ready.pop(0);ordered.append(key)
        for child in sorted(edges[key],key=rank.__getitem__):
            incoming[child]-=1
            if incoming[child]==0:ready.append(child)
    if len(ordered)!=len(operations):raise ValueError('Topology command ordering has a cycle')
    ids={key:'o'+str(index) for index,key in enumerate(ordered)}
    columns['operations']='list';header=list(columns)
    for row in rows:
        row['operations']=' '.join(ids[key] for key in ordered if row['topology'] in owners[key])
    tabs['configs']=table(columns,['key'],header,[[r.get(k,0) for k in header] for r in rows])
    steps=[]
    for key in ordered:
        c=operations[key];condition=f'in("{ids[key]}", cfg.operations)'
        if c.get('_when'):
            name,op,expr=c['_when'];condition+=f' && {name} >= {expr}'
        steps.append({'command':c['command'],'params':template(c['params']),'when':condition})
    steps += [dict(command='component.metadata.set',params={'component':'${code}','part_number':'${code}','description':'${desc}','material':'${mat}'}),
        dict(command='document.metadata.set',params={'values':{'part_number':'${code}','description':'${desc}'}})]
    return {'package':dict(grammar={'alternatives':[tokens],'refuse':S.REFUSAL},tables=tabs,defaults=defaults,lookups=lookups,vars=variables,rules=rules,steps=steps,insert={'component':'${code}'}),'dimension_vars':numbers}


def sweep(rng,n):
    # Every catalogue row is already in codes.txt; boundary mutations are explicit
    # invalid fixtures there rather than unsupported random option strings.
    return []
