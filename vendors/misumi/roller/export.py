"""Description for tools/export-package; publishing still requires real spec results."""
import json
from runtime.package_export import table
from vendors.misumi.roller import model
from vendors.misumi.roller.parametric import groups


def cells(command):
    """Flatten numeric leaves into typed table columns; leave flags and text literal."""
    values=[]
    def visit(v):
        if isinstance(v,bool): return v
        if isinstance(v,(int,float)):
            i=len(values);values.append(v);return ('number',i)
        if isinstance(v,list): return [visit(x) for x in v]
        if isinstance(v,dict): return {k:visit(x) for k,x in v.items()}
        return v
    return visit(command['params']),values


def describe(gen):
    rows=list(model.table(gen.dir).values()); gg=groups(rows)
    meta=[]; tables={}; steps=[]
    lookups=[dict(table='codes',key={'code':'code'},**{'as':'s'},missing=model.MESSAGE)]
    variables=[dict(name=n,expr='s.'+n) for n in ['D','d','L']]
    for k,group in enumerate(gg):
        groupname=f'g{k}'; keyname=f'key{k}'

        recipes=[json.loads(r['recipe']) for r in group]
        unique={}; dimensions={}
        for row,recipe in zip(group,recipes):
            key=json.dumps([cells(c)[1] for c in recipe],separators=(',',':'))
            if key not in unique: unique[key]=(f'd{len(unique)}',recipe)
            dimensions[row['code']]=unique[key][0]
        for row in group: meta.append([row['code'],groupname,row['material'],row['D'],row['d'],row['L'],row['source'],row['page'],row['status'],dimensions[row['code']]])
        for j,cmd in enumerate(recipes[0]):
            layout,seed=cells(cmd); alias=f'p{k}_{j}'
            if seed:
                fields=['key']+[f'v{i}' for i in range(len(seed))]
                data=[['_']+seed]+[[key]+cells(recipe[j])[1] for key,recipe in unique.values()]
                tables[alias]=table(dict(key='text',**{f'v{i}':'number' for i in range(len(seed))}),['key'],fields,data)
                lookups.append(dict(table=alias,key={'key':'s.'+keyname},**{'as':alias}))
            def subst(v):
                if isinstance(v,tuple): return '${'+alias+'.v'+str(v[1])+'}'
                if isinstance(v,list): return [subst(x) for x in v]
                if isinstance(v,dict): return {n:subst(x) for n,x in v.items()}
                return v
            steps.append(dict(command=cmd['command'],params=subst(layout),when=f's.topology == "{groupname}"'))
    fields=['code','topology','material','D','d','L','source','page','status','dimensions']+[f'key{k}' for k in range(len(gg))]
    for row in meta:
        row.extend(row[9] if row[1]==f'g{k}' else '_' for k in range(len(gg)))
    tables['codes']=table({n:'number' if n in ['D','d','L'] else 'text' for n in fields},['code'],fields,meta)
    variables.append(dict(name='description',expr='concat("MISUMI Economy '+gen.dir.name+' ", code, "; ", s.material, "; nominal catalogue dimensions. Bearing internals, edge breaks, crown interpolation and surface finish (appearance, approximate).")'))
    props=dict(part_number='${code}',description='${description}',material='${s.material}')
    steps.extend([dict(command='component.metadata.set',params=dict(component='Roller',**props)),dict(command='document.metadata.set',params=dict(values=props))])
    return dict(package=dict(grammar=dict(alternatives=[[dict(field='code',enum=[r['code'] for r in rows])]],refuse=model.MESSAGE),tables=tables,
        lookups=lookups,vars=variables,steps=steps,insert=dict(component='Roller')),dimension_vars=['D','d','L'])
