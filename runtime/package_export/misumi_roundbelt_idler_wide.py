"""Catalogue idler export; publication requires release check evidence."""
from . import table


def describe(gen):
    mod = gen.module('idler')
    parts = []
    for row in mod.ROWS:
        for suffix in ('', 'M', 'A', 'S', 'N', 'NM', 'NA', 'NS'):
            if suffix.startswith('N') and row['standard_only']:
                continue
            parts.append(mod.parse(f'E-{mod.PREFIX}{suffix}{row["PD"]:g}-{row["R"]:g}'))
    names = list(mod.values(parts[0]))
    header = ['code', 'description', 'material', 'threaded'] + names + ['source', 'page', 'status']
    rows = [[p.code, p.description, p.material, int(p.threaded)] +
            [mod.values(p)[n] for n in names] +
            [p.row['source'], p.row['page'], 'needs_review'] for p in parts]
    columns = dict(code='text', description='text', material='text', threaded='number',
                   **{n: 'number' for n in names}, source='text', page='text', status='text')
    # Cylinder bases must be evaluated before emitting package commands, too.
    numeric = {'diameter', 'height', 'base', 'origin', 'points', 'start', 'through', 'end'}
    def convert(v):
        if isinstance(v, list):
            return [convert(x) for x in v]
        return '${'+v+'}' if isinstance(v, str) else v
    seed = next(p for p in parts if p.threaded)
    steps = []
    conditional = False
    for command in mod.geometry(seed, True)[1:]:
        params = command['params']
        if params.get('name') == 'Swaged shaft envelope':
            conditional = True
        step = dict(command=command['command'], params={k: convert(v) if k in numeric else v for k,v in params.items()})
        if conditional:
            step['when'] = 'row.threaded == 1'
        steps.append(step)
    steps += [dict(command='component.metadata.set', params=dict(component='Idler', part_number='${code}', description='${row.description}', material='${row.material}')),
              dict(command='document.metadata.set', params=dict(values=dict(part_number='${code}', description='${row.description}')))]
    return dict(package=dict(grammar=dict(alternatives=[[dict(field='code', enum=[p.code for p in parts])]], refuse=mod.MESSAGE),
                             tables=dict(sizes=table(columns, ['code'], header, rows)),
                             lookups=[dict(table='sizes', **{'as':'row'}, key=dict(code='code'))],
                             vars=[dict(name=n, expr='row.'+n) for n in names], steps=steps,
                             insert=dict(component='Idler')), dimension_vars=names)


def sweep(rng, n):
    return []
