"""Additive v1 package adapter for table-driven MISUMI pivot/cantilever families."""
import itertools
from . import table
from runtime.table import read_csv,num
from vendors.misumi.pin import common

def describe(gen):
    data=common.rows(gen.dir);first=next(iter(data.values()));kind=first['kind'];shaft=kind.startswith('shaft')
    options=['F','N','MA'] if shaft else ['F','E'] if kind=='set-flat' else []
    alternatives=[]
    for order in (list(itertools.permutations(options)) if options else [()]):
        tokens=[{'field':'key','enum':list(data)},{'lit':'-'},{'field':'input_length','decimal':{'min':0,'max':99999,'digits':6}}]
        for name in order:tokens.append({'optional':[{'lit':'-'+name},{'field':'opt_'+name,'decimal':{'min':0,'max':99999,'digits':6}}],'default':{'opt_'+name:-1}})
        alternatives.append(tokens)
    raw=read_csv(gen.dir/'data/configurations.csv');headers=list(raw[0])
    columns={k:'number' if isinstance(first[k],(float,int)) and k!='MA' else 'text' for k in headers}
    # Allowed MA values and pilot clearances remain table values in the export.
    clear={num(r['MA']):num(r['minimum']) for r in read_csv(gen.dir/'data/tap-clearance.csv')} if (gen.dir/'data/tap-clearance.csv').exists() else {}
    extra=['configurable','ma0','ma1','ma2','ma3','min0','min1','min2','min3']
    records=[]
    for key,r in data.items():
        mas=[float(x) for x in str(r['MA']).split('|')] if r['MA'] else []
        mas+=(4-len(mas))*[-1]
        records.append([r[k] for k in headers]+[int('XN' in r['type'])]+mas+[clear.get(m,0) for m in mas])
    columns.update({k:'number' for k in extra});headers+=extra
    vars=[{'name':'code','expr':'upper(code_in)'}]
    for name in common.INPUTS:
        exp=('input_length' if (name=='Y' and shaft or name=='L' and not shaft) else 'r.lmin' if name=='L' else 'r.Ymin' if name=='Y' else f'r.{name}')
        if name=='MA':exp='0'
        if name in options:exp=f'opt_{name} >= 0 ? opt_{name} : {exp}'
        vars.append({'name':name,'expr':exp})
    for name in first:
        if name in common.INPUTS or not isinstance(first[name],(int,float)):continue
        vars.append({'name':name,'expr':'r.'+name})
    vars += [{'name':'wrench_span','expr':'Y < flat_threshold ? Y : flat_length'},{'name':'tip','expr':'r.N'},{'name':'mount_length','expr':'r.configurable == 1 ? N : M*1.5'},
             {'name':'desc','expr':'concat(code, "; ", r.material, "; ", r.surface, "; diameter tolerance ", r.tolerance, " (", fmt(upper,3), "/", fmt(lower,3), " mm); nominal catalogue dimensions.")'}]
    conditions=[]
    if shaft:
        conditions += ['opt_F < 0','(r.configurable == 1) != (opt_N >= 0)','(r.MA != "0") != (opt_MA >= 0)',
                       'Y < Ymin || Y > Ymax || F < Fmin || F > Fmax','Y != round(Y) || F != round(F)',
                       'r.configurable == 1 && (N < Nmin || N > Nmax || N != round(N))',
                       'r.MA != "0" && (MA != round(MA) || !(MA == r.ma0 || MA == r.ma1 || MA == r.ma2 || MA == r.ma3))']
        if kind=='shaft-tap':conditions += ['Y+F < (MA == r.ma0 ? r.min0 : MA == r.ma1 ? r.min1 : MA == r.ma2 ? r.min2 : r.min3)']
        if kind=='shaft-screw-tap':conditions += ['Y+F-2*MA < tmin']
    else:
        conditions += ['L < lmin || L > lmax || abs(L/step-round(L/step)) > 0.0000001']
        if kind=='set-flat':conditions += ['opt_F < 0 || opt_E < 0 || F != round(F) || E != round(E) || E < 1 || E > 50 || (F != 0 && (F < 2 || F > L/2)) || F+E > L']
    def convert(x):
        if isinstance(x,str):return '${'+x[1:]+'}' if x.startswith('=') else '${code}' if x=='Pin' else x
        if isinstance(x,list):return [convert(v) for v in x]
        if isinstance(x,dict):return {k:convert(v) for k,v in x.items()}
        return x
    sizes=sorted({float(x) for r in data.values() for key in ('M','MA') for x in str(r[key]).split('|') if float(x)>0})
    steps=[]
    for cmds,condition in common.recipe(kind,sizes):
        for command in convert(cmds):
            if condition:command['when']=f'{condition[0]} == {condition[1]:g}'
            steps.append(command)
    steps += [{'command':'component.metadata.set','params':{'component':'${code}','part_number':'${code}','description':'${desc}','material':'${r.material}; ${r.surface}'}}, {'command':'document.metadata.set','params':{'values':{'part_number':'${code}','description':'${desc}'}}}]
    return {'package':{'grammar':{'alternatives':alternatives,'refuse':common.MESSAGE},'tables':{'configurations':table(columns,['key'],headers,records)},'lookups':[{'table':'configurations','as':'r','key':{'key':'key'},'missing':common.MESSAGE}],'vars':vars,'rules':[{'when':x,'refuse':common.MESSAGE} for x in conditions],'steps':steps,'insert':{'component':'${code}'}},'dimension_vars':['D','L','Y','F','N','M','MA','H']}
