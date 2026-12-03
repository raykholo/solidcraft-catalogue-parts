"""Finite catalogue configuration tables for electric cylinder command templates."""
from itertools import product
from runtime.package_export import table


def describe(gen):
    module = gen.module('cylinder')
    radial = 'ECRL' in module.D['model']
    directions = ('BC', 'BL', 'BR', 'BM') if radial else ('BC', 'RC')
    builds = []
    for stroke, lead, motor, sensors, direction in product(module.L, module.D['leads'].split('|'), module.MOTOR, range(4), directions):
        code = f"{module.D['model']}-{lead}-S{stroke}-{direction}-" + ('' if radial else 'RA0-') + motor + ('' if radial else '-FA') + f'-C{sensors}'
        part, commands = module.parse_build(code)
        builds.append((code, commands))
    # Preserve command order with optional slots. The geometry values are derived
    # from cited rows by the generator; no catalogue dimensions live here.
    slots = []
    mapped = []
    for code, commands in builds:
        entries = {}
        for command in commands:
            params = command['params']
            key = (command['command'], params.get('name', ''))
            if command['command'] == 'component.create': key = (command['command'], '')
            entries[key] = command
            if key not in slots:
                # Optional thread variants share the same insertion point.
                before = next((i for i, slot in enumerate(slots) if slot[0].endswith('metadata.set')), len(slots))
                slots.insert(before, key)
        mapped.append((code, entries))
    edges={slot:set() for slot in slots}
    for _,entries in mapped:
        keys=list(entries)
        for a,b in zip(keys,keys[1:]): edges[b].add(a)
    ordered=[]
    while len(ordered)<len(slots):
        ready=next(slot for slot in slots if slot not in ordered and edges[slot].issubset(ordered))
        ordered.append(ready)
    slots=ordered
    tables = {}; lookups = []; steps = []
    for index, slot in enumerate(slots):
        sample = next(entries[slot]['params'] for _, entries in mapped if slot in entries)
        leaves = []
        def flatten(value, path=()):
            if isinstance(value, dict): return {k: flatten(v, path+(k,)) for k,v in value.items()}
            if isinstance(value, list): return [flatten(v, path+(i,)) for i,v in enumerate(value)]
            name = 'v'+str(len(leaves)); leaves.append((name, path, value))
            return '${r'+str(index)+'.'+name+'}'
        template = flatten(sample)
        columns = {'code':'text','present':'number'}
        columns.update({key:'number' if isinstance(value,(int,float)) else 'text' for key,_,value in leaves})
        columns.update(source='text',page='text',status='text')
        header = list(columns); records = []
        for code, entries in mapped:
            selected = entries.get(slot)
            values = []
            for _, path, default in leaves:
                value = selected['params'] if selected else sample
                for key in path: value = value[key]
                values.append(value)
            records.append([code,int(selected is not None),*values,'S2',module.D['page'],'published'])
        name = 'command'+str(index)
        tables[name] = table(columns,['code'],header,records)
        lookups.append({'table':name,'as':'r'+str(index),'key':{'code':'code'},'missing':'Unsupported catalogue configuration; reducers and accessories are not modelled'})
        steps.append({'command':slot[0],'params':template,'when':'r'+str(index)+'.present == 1'})
    package = {'grammar':{'alternatives':[[{'field':'code','enum':[code for code,_ in builds]}]],'refuse':'Unsupported catalogue configuration; reducers and accessories are not modelled'},'tables':tables,'lookups':lookups,'vars':[],'rules':[],'steps':steps}
    return {'package':package,'dimension_vars':[]}
