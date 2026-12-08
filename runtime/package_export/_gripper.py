"""Data-only export of the catalogue gripper builders.

Finite catalogue rows become typed command-parameter tables. Commands remain
ordinary package steps; no Python or serialized executable code enters a package.
The regular exporter retains its Checked gate and owns all generated JSON.
"""
from . import table

def code_with_options(code, opts):
    return code.strip().upper()+''.join(' '+k.upper() for k,v in sorted(opts.items()) if v)

def _shape(value):
    if isinstance(value,dict):return tuple((k,_shape(v)) for k,v in sorted(value.items()))
    if isinstance(value,list):return ('list',tuple(_shape(v) for v in value))
    if isinstance(value,bool):return ('bool',value)
    return 'number' if isinstance(value,(int,float)) else 'text'

def _leaves(value,path=()):
    if isinstance(value,dict):
        for k,v in sorted(value.items()):yield from _leaves(v,path+(k,))
    elif isinstance(value,list):
        for i,v in enumerate(value):yield from _leaves(v,path+(i,))
    else:yield path,value

def _replace(value,replacements,path=()):
    if path in replacements:return replacements[path]
    if isinstance(value,dict):return {k:_replace(v,replacements,path+(k,)) for k,v in value.items()}
    if isinstance(value,list):return [_replace(v,replacements,path+(i,)) for i,v in enumerate(value)]
    return value

def describe(gen):
    module=gen.module('gripper');builds={};models=[]
    for d in module.MODELS:
        for cable in (1,3,5):
            code=d['stem']+'-'+d['protocol']+'-L'+str(cable)
            for opened in ([False,True] if d['stroke'] else [False]):
                part=module.Gripper(code,d,opened);key=code+(' OPEN' if opened else '')
                builds[key]=module.commands(part)[1:]
                models.append([key,code,d['L'],d['W'],d['H'],d['stroke'],int(opened),'S1',d['page'],'derived'])
    codes=list(builds);tables={'models':table(dict(raw='text',code='text',L='number',W='number',H='number',stroke='number',opening='number',source='text',page='text',status='text'),['raw'],['raw','code','L','W','H','stroke','opening','source','page','status'],models)}
    lookups=[{'table':'models','as':'model','key':{'raw':'raw'},'missing':module.MESSAGE}];steps=[]
    for index in range(max(map(len,builds.values()))):
        groups={}
        for code,cmds in builds.items():
            if index<len(cmds):
                cmd=cmds[index];sig=(cmd['command'],_shape(cmd['params']))
                groups.setdefault(sig,{})[code]=cmd['params']
        for (command,_),params in groups.items():
            name='c'+str(len(steps));sample=next(iter(params.values()));paths=list(_leaves(sample));vary=[]
            for path,value in paths:
                vals=[dict(_leaves(v))[path] for v in params.values()]
                if any(v!=value for v in vals):vary.append((path,value))
            columns={'raw':'text','enabled':'number'}
            replacements={}
            for i,(path,value) in enumerate(vary):
                col='v'+str(i);columns[col]='number' if isinstance(value,(int,float)) else 'text';replacements[path]='${'+name+'.'+col+'}'
            header=list(columns)+['source','page','status'];rows=[]
            for code in codes:
                leaves=dict(_leaves(params.get(code,sample)))
                rows.append([code,int(code in params)]+[leaves[path] for path,_ in vary]+['S1',next(m[8] for m in models if m[0]==code),'derived'])
            columns.update(source='text',page='text',status='text')
            tables[name]=table(columns,['raw'],header,rows)
            lookups.append({'table':name,'as':name,'key':{'raw':'raw'}})
            steps.append({'command':command,'params':_replace(sample,replacements),'when':name+'.enabled == 1'})
    grammar=[]
    for d in module.MODELS:
        grammar.append([{'lit':d['stem']+'-'+d['protocol']+'-L','nocase':True},{'field':'cable','enum':['1','3','5']},{'optional':[{'lit':' OPEN','nocase':True}]}])
    return {'package':{'grammar':{'alternatives':grammar,'refuse':module.MESSAGE},'defaults':{'raw':'upper(code_in)'},'tables':tables,'lookups':lookups,'vars':[{'name':'code','expr':'model.code'},{'name':'L','expr':'model.L'},{'name':'W','expr':'model.W'},{'name':'H','expr':'model.H'},{'name':'stroke','expr':'model.stroke'},{'name':'opening','expr':'model.opening'}],'steps':steps,'insert':{'component':'${code}'}},'dimension_vars':['L','W','H','stroke','opening']}

def sweep(gen, rng, n):
    module=gen.module('gripper');codes=[]
    for d in module.MODELS:
        for protocol in ('T0','T1','T9'):
            for cable in (1,2,3,5):codes.append(d['stem']+'-'+protocol+'-L'+str(cable))
    return codes+['INVALID','E-ELGPS99-999-T0-L5']
