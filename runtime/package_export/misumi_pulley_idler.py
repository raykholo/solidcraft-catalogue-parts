"""MISUMI idlers: explicit catalogue selections and the shared tooth-groove graph."""
from . import table

def describe(gen):
    co=gen.module('idler')
    keys=['code','description','material',*co.parameters(co.Idler(next(iter(co.SIZES.values())))), 'source','page','status']
    data=[]
    for row in co.SIZES.values():
        s=co.Idler(row)
        v=dict(code=s.code,description=s.description,material=s.material+'; '+s.surface,
               **co.parameters(s),source=s.source,page=s.page,status=s.status)
        data.append([v[k] for k in keys])
    aliases=[]
    for r in co.SIZES.values():
        aliases.append([r['code'],r['code'],r['source'],r['page'],r['status']])
        if r['layout']=='center' and r['profile']!='flat':
            alias=r['type']+str(r['teeth'])+'-'+r['profile']
            aliases.append([alias,r['code'],r['source'],r['page'],r['status']])
    columns={k:'number' if k in co.parameters(co.Idler(next(iter(co.SIZES.values())))) else 'text' for k in keys}
    # String expressions match the native command builder's expression arguments.
    v={k:'${concat("", s.'+k+')}' for k in co.parameters(co.Idler(next(iter(co.SIZES.values()))))}
    steps=[]
    for cmd in co.geometry(v,60):
        if cmd['command']=='timeline.suppress': continue
        name=cmd['params'].get('name','')
        if name=='Tooth land':cmd['when']='s.teeth > 0'
        if name in ('Near flange (appearance, approximate)','Far flange (appearance, approximate)'):cmd['when']='s.F > s.OD'
        if name in ('Bearing seat 2','Bearing 2','Bearing bore 2'): cmd['when']='s.pair > 0'
        if name.startswith('Groove '): cmd['when']='s.teeth > '+str(int(name.split()[1])-1)
        steps.append(cmd)
    steps += [dict(command='component.metadata.set',params=dict(component='${code}',part_number='${code}',description='${s.description}',material='${s.material}')),
              dict(command='document.metadata.set',params=dict(values=dict(part_number='${code}',description='${s.description}')))]
    return dict(package=dict(
        grammar=dict(alternatives=[[dict(field='raw',enum=[r[0] for r in aliases])]],refuse=co.MESSAGE),
        tables=dict(sizes=table(columns,['code'],keys,data),
          ordering=table({k:'text' for k in ('input','code','source','page','status')},['input'],['input','code','source','page','status'],aliases)),
        lookups=[dict(table='ordering',key=dict(input='raw'),**{'as':'ordering'}),
                 dict(table='sizes',key=dict(code='ordering.code'),**{'as':'s'})],
        vars=[dict(name='code',expr='ordering.code')]+[dict(name=k,expr='s.'+k) for k in ('OD','F','W','d')],
        rules=[],steps=steps,insert=dict(component='${code}')),
        dimension_vars=['OD','F','W','d'])

def sweep(rng,n):
    from runtime import registry
    g=registry.Generator(registry.ROOT/'vendors/misumi/pulley/idler')
    codes=[c.code for c in g.codes()]
    return codes[:n]
