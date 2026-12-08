"""Finite catalogue configuration tables for electric cylinder command templates."""
from itertools import product
from runtime.package_export import table


def describe(gen):
    module = gen.module('cylinder')
    radial = 'ECRL' in module.D['model']
    directions = ('BC', 'BL', 'BR', 'BM') if radial else ('BC', 'RC')
    builds = []
    coordinates = {}
    axes = ("stroke", "lead", "motor", "sensors", "direction")
    for stroke, lead, motor, sensors, direction in product(module.L, module.D['leads'].split('|'), module.MOTOR, range(4), directions):
        code = f"{module.D['model']}-{lead}-S{stroke}-{direction}-" + ('' if radial else 'RA0-') + motor + ('' if radial else '-FA') + f'-C{sensors}'
        part, commands = module.parse_build(code)
        builds.append((code, commands))
        coordinates[code] = tuple(map(str, (stroke, lead, motor, sensors, direction)))
    # Preserve command order with optional slots. The geometry values are derived
    # from cited rows by the generator; no catalogue dimensions live here.
    slots = []
    mapped = []
    for code, commands in builds:
        entries = {}
        occurrences = {}
        for command in commands:
            params = command['params']
            key = (command['command'], params.get('name', ''))
            if command['command'] == 'component.create': key = (command['command'], '')
            occurrence = occurrences.get(key, 0)
            occurrences[key] = occurrence + 1
            key = (*key, occurrence)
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
    def factor(values):
        if all(value == values[0] for value in values):
            return values[0]
        if all(isinstance(value, str) and value.startswith(code)
               for value, (code, _) in zip(values, mapped)):
            suffixes = [value[len(code):] for value, (code, _) in zip(values, mapped)]
            if len(set(suffixes)) == 1:
                return '${code_in}' + suffixes[0]
        deps = []
        coords = [coordinates[code] for code, _ in mapped]
        for axis in range(len(axes)):
            groups = {}
            for coord, value in zip(coords, values):
                projection = coord[:axis] + coord[axis + 1:]
                groups.setdefault(projection, set()).add(value)
            if any(len(group) > 1 for group in groups.values()):
                deps.append(axis)
        unique = {}
        for coord, value in zip(coords, values):
            key = tuple(coord[i] for i in deps)
            if key in unique:
                assert unique[key] == value
            unique[key] = value
        name = 'v' + str(len(tables))
        columns = {axes[i]: 'text' for i in deps}
        columns.update(value='number' if isinstance(values[0], (int, float)) else 'text',
                       source='text', page='text', status='text')
        tables[name] = table(columns, [axes[i] for i in deps], list(columns),
                             [[*key, value, 'S2', module.D['page'], 'needs_review']
                              for key, value in unique.items()])
        lookups.append({'table': name, 'as': name,
                        'key': {axes[i]: axes[i] for i in deps}})
        return '${' + name + '.value}'
    for slot in slots:
        # Package.run creates the insert component before expanding steps.
        if slot[0] == 'component.create':
            continue
        sample = next(entries[slot]['params'] for _, entries in mapped if slot in entries)
        def flatten(value, path=()):
            if isinstance(value, dict):
                return {k: flatten(v, path+(k,)) for k, v in value.items()}
            if isinstance(value, list):
                return [flatten(v, path+(i,)) for i, v in enumerate(value)]
            values = []
            for _, entries in mapped:
                current = entries.get(slot, {'params': sample})['params']
                for key in path:
                    current = current[key]
                values.append(current)
            return factor(values)
        template = flatten(sample)
        present = factor([int(slot in entries) for _, entries in mapped])
        step = {'command': slot[0], 'params': template}
        if isinstance(present, str):
            step['when'] = present[2:-1] + ' == 1'
        steps.append(step)
    grammar = [{'lit': module.D['model'] + '-'},
               {'field': 'lead', 'enum': module.D['leads'].split('|')},
               {'lit': '-S'}, {'field': 'stroke', 'enum': list(map(str, module.L))},
               {'lit': '-'}, {'field': 'direction', 'enum': list(directions)},
               {'lit': '-' if radial else '-RA0-'},
               {'field': 'motor', 'enum': list(module.MOTOR)},
               {'lit': '-C' if radial else '-FA-C'},
               {'field': 'sensors', 'enum': list(map(str, range(4)))}]
    package = {'grammar': {'alternatives': [grammar], 'refuse': 'Unsupported catalogue configuration; reducers and accessories are not modelled'},
               'tables': tables, 'lookups': lookups, 'vars': [], 'rules': [], 'steps': steps, 'insert': {'component': '${code_in}'}}
    return {'package': package, 'dimension_vars': []}
