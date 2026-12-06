"""Resolve local body names against the names of a built, inserted design."""
from copy import deepcopy


def measure_with_names(run_measure, sc, commands, out, tag, aliases=None):
    requested = {c['params']['body'] for c in commands
                 if c['command'] == 'model.faces' and 'body' in c['params']}
    if not requested:
        return run_measure(sc, commands, out, tag)
    listing = run_measure(sc, [{'command': 'inspect.measure', 'params': {}}], out, tag+'-body-names')
    names = [b.get('name', b.get('body')) for b in listing[0]['bodies']]
    mapping = dict(aliases or {})
    for local in requested:
        if local in mapping:
            continue
        if local in names:
            continue
        matches = [name for name in names if isinstance(name, str) and name.endswith(local)
                   and len(name) > len(local) and not name[-len(local)-1].isalnum()]
        if len(matches) != 1:
            raise ValueError(f'Cannot resolve body {local!r} uniquely in {names!r}')
        mapping[local] = matches[0]
    cmds = deepcopy(commands)
    for c in cmds:
        if c['command'] == 'model.faces':
            p = c['params']; p['body'] = mapping.get(p['body'], p['body'])
    results = run_measure(sc, cmds, out, tag)
    inverse = {v:k for k,v in mapping.items()}
    # Preserve the checker's local labels while retaining all measured geometry.
    for command, result in zip(commands, results):
        if command['command'] == 'inspect.measure':
            for body in result['bodies']:
                for key in ('name', 'body'):
                    if key in body: body[key] = inverse.get(body[key], body[key])
    return results
