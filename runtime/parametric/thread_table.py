"""Compile explicitly grouped, table-selected thread alternatives on capable hosts."""
from copy import deepcopy


def adopt(commands, columns, features, rows, groups):
    """Return independent geometry/table lists; callers retain the untouched fallback.

    Each group is (parameter, [old feature names]). A row may enable at most one
    alternative. The first feature owns the replacement; suppression is retained
    for optional groups. All designation values come from the original commands.
    """
    commands, columns, features, rows = deepcopy((commands, columns, features, rows))
    mapping = {}
    parameters = []
    for parameter, names in groups:
        holes = {c['params']['name']: c for c in commands
                 if c['command'] in {'solid.hole', 'solid.thread'} and c['params'].get('name') in names}
        if set(holes) != set(names):
            raise ValueError(f'incomplete thread group {parameter}')
        key = 'thread' if holes[names[0]]['command'] == 'solid.hole' else 'designation'
        sizes = {n: holes[n]['params'][key] for n in names}
        seed = names[0]
        parameters.append({'command': 'parameters.add', 'params': {
            'name': parameter, 'expression': sizes[seed], 'unit': 'text'}})
        holes[seed]['params'][key] = parameter
        columns.append(parameter)
        for _, values in rows:
            live = [n for n in names if str(values.get('suppress:' + n, False)).lower() != 'true']
            if len(live) > 1:
                raise ValueError(f'overlapping alternatives in {parameter}')
            values['param:' + parameter] = sizes[live[0]] if live else sizes[seed]
            for n in names:
                values.pop('suppress:' + n, None)
            values['suppress:' + seed] = not live
        for n in names:
            mapping[n] = seed
        features = [f for f in features if f not in names[1:]]
    result = list(parameters)
    removed = {n for n, seed in mapping.items() if n != seed}
    for command in commands:
        p = command['params']
        if command['command'] in {'solid.hole', 'solid.thread'} and p.get('name') in removed:
            continue
        if command['command'] == 'timeline.suppress' and p.get('feature') in removed:
            continue
        if command['command'].startswith('solid.pattern.') and 'features' in p:
            p['features'] = list(dict.fromkeys(mapping.get(n, n) for n in p['features']))
        result.append(command)
    return result, columns, features, rows


def write_plan(package, commands, rows):
    """Save catalogue selections for the CI rebuild proof (only on adopted builds)."""
    import json
    from pathlib import Path
    parameters = {c['params']['name'] for c in commands
                  if c['command'] == 'parameters.add' and c['params'].get('unit') == 'text'}
    holes = [(c['params'].get('thread', c['params'].get('designation')), c['params']['name'])
             for c in commands if c['command'] in {'solid.hole', 'solid.thread'}]
    groups = {p: name for p, name in holes if p in parameters}
    plan = {name: {
        'parameters': {k.removeprefix('param:'): str(v) for k, v in values.items() if k.startswith('param:')},
        'threads': {p: values['param:' + p] for p, f in groups.items()
                    if 'param:' + p in values and str(values.get('suppress:' + f, False)).lower() != 'true'},
        'suppressed': {k.removeprefix('suppress:'): str(v).lower() == 'true'
                       for k, v in values.items() if k.startswith('suppress:')},
    } for name, values in rows}
    Path(package, 'thread-plan.json').write_text(json.dumps({'rows': plan}, indent=1))
