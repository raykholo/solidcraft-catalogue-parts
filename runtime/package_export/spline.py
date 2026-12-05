"""Additive package description shared by the MISUMI ball spline families."""
import copy
import json
from runtime.table import read_csv, num
from runtime.package_export import table
from vendors.misumi.spline import common


def describe(gen):
    rows,rules=common.tables(gen.dir/'data');kind=rows[0]['kind']
    fields={'plain':[], 'one-tapped':['M'], 'both-tapped':['M','N'], 'one-stepped':['P','F'],
            'both-stepped':['P','F','Q','E'], 'threaded':['P','F','M','B'], 'threaded-tapped':['P','F','M','B','N']}[kind]
    grammar=[{'field':'type','enum':sorted({r['type'] for r in rows})}, {'field':'diameter','int':{'min':0,'max':99}},
             {'lit':'-'},{'field':'L','int':{'min':0,'max':9999}}]
    for n in fields:grammar += [{'lit':'-'+n},{'field':n,'int':{'min':0,'max':9999}}]
    grammar += [{'flags':{'field':'options','options':[{'code':'-NTW','value':'NTW'},{'code':'-NKR','value':'NKR'}],'max':2}}]
    hdr=list(rows[0]);cols={k:'text' if k in ('type','kind','source','page','status') else 'list' if k in ('threads','steps','external') else 'number' for k in hdr}
    recs=[]
    for r in rows:
        recs.append([str(r[k]).replace('|',' ') if k in ('threads','steps','external') and r[k] is not None else '0' if k in ('threads','steps','external') else r[k] for k in hdr])
    tables={'sizes':table(cols,['type','D'],hdr,recs)}
    defaults={n:'0' for n in ('M','N','P','F','Q','E','B') if n not in fields}
    vars_=[{'name':'code','expr':'code_in'},{'name':'nuts','expr':'in("NTW", options) ? 2 : 1'},
           {'name':'plated','expr':'in("NKR", options)'},
           {'name':'desc','expr':'concat('+json.dumps(common.DESCRIPTION)+', plated ? " Nickel plating (appearance, approximate)." : "")'},
           {'name':'mat','expr':json.dumps(common.MATERIAL)}]
    for n in ('D','d','D1','L1','D2','H','pcd','X','Y','Z'):vars_.append({'name':n,'expr':'r.'+n})
    # Rule scalars remain table sourced, including their individual provenance.
    rawrules=read_csv(gen.dir/'data/rules.csv')
    tables['rules']=table({'name':'text','value':'number','source':'text','page':'text','status':'text'},['name'],list(rawrules[0]),[[num(r[k]) for k in rawrules[0]] for r in rawrules])
    lookups=[{'table':'sizes','as':'r','key':{'type':'type','D':'diameter'},'missing':'No catalogue row for this type and diameter'}]
    for n in rules:
        defaults['key_'+n]=json.dumps(n);lookups.append({'table':'rules','as':'rule_'+n,'key':{'name':'key_'+n}})
        vars_.append({'name':n,'expr':'rule_'+n+'.value'})
    vars_.append({'name':'tap_factor','expr':'tap_depth_factor' if 'tap_depth_factor' in rules else '0'})
    restrictions=[{'when':'L < r.lmin || L > r.lmax','refuse':'Length outside the catalogue range'}]
    for n in fields:
        selection='steps' if n in ('P','Q') else 'external' if n=='M' and 'threaded' in kind else 'threads' if n in ('M','N') else None
        if selection:restrictions.append({'when':f'!in(concat("", {n}), r.{selection})','refuse':n+' is not in the catalogue selection for this diameter'})
    if 'stepped' in kind or 'threaded' in kind:
        minimum='threaded_step_min' if 'threaded' in kind else 'step_min'
        for dia,length in [('P','F')]+([('Q','E')] if kind=='both-stepped' else []):
            restrictions.append({'when':f'{length} < {minimum} || {length} > ({dia} == special_diameter ? special_length_max : {dia}*step_length_factor)','refuse':'Step length outside the catalogue range'})
    if 'threaded' in kind:
        restrictions += [{'when':'B < thread_length_min || B > (M == special_diameter ? special_length_max : M*step_length_factor) || F < B+shoulder_margin','refuse':'Thread length must satisfy the catalogue B range and F >= B + 2'},
                         {'when':'M > P','refuse':'External thread diameter M must not exceed P'}]
    restrictions.append({'when':'F+E+nuts*L1 > L','refuse':'The unmachined shaft span must accommodate the selected nuts'})
    steps=[];when=None
    for c in common.geometry({'d':rows[0]['d'],'hole_count':rules['hole_count']},kind,True,nut_shapes=[(i,f) for i in (1,2) for f in (False,True)]):
        st=copy.deepcopy(c);p=st['params']
        if c['command']=='sketch.create':
            name=p['name']
            when=None if name=='Shaft profile' else f'nuts >= {name[3]} && D2 '+('> 0' if 'Round' in name else '== 0')
        def expression(v):return [expression(x) for x in v] if isinstance(v,list) else '${'+v.replace(' deg','')+'}' if isinstance(v,str) else v
        for n in ('points','position','base','diameter','height','cb_diameter','cb_depth','depth'):
            if n in p:p[n]=expression(p[n])
        if when:st['when']=when
        steps.append(st)
    for label,n,x in [('Left','M',0),('Right','N','${L}')]:
        if label=='Left' and kind not in ('one-tapped','both-tapped'):continue
        if label=='Right' and kind not in ('both-tapped','threaded-tapped'):continue
        steps.append({'command':'solid.hole','params':{'position':[x,0,0],'thread':'M${'+n+'}','depth':'${tap_factor*'+n+'}','targets':['Shaft'],'name':label+' tap'}})
    if 'threaded' in kind:steps.append({'command':'solid.thread','params':{'face':['${B/2}','${M/2}',0],'designation':'M${M}','extent':'length','length':'${B}','from':[0,'${M/2}',0],'name':'External thread'}})
    steps += [{'command':'component.metadata.set','params':{'component':'${code}','part_number':'${code}','description':'${desc}','material':'${mat}'}},
              {'command':'document.metadata.set','params':{'values':{'part_number':'${code}','description':'${desc}'}}}]
    return {'package':{'grammar':{'alternatives':[grammar],'refuse':common.SHAPE_ERROR},'tables':tables,'defaults':defaults,'lookups':lookups,'vars':vars_,'rules':restrictions,'steps':steps,'insert':{'component':'${code}'}},'dimension_vars':['D','L','P','F','Q','E','M','N','B','nuts']}


def sweep(rng,n):
    return []  # codes.txt covers every cited row; free-field sweeps live in the parametric contract test.
