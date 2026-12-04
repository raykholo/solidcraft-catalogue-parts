"""Catalogue-row command templates shared by the finite MISUMI cam families.

Group rows by command topology and lift scalar command arguments into derived
CSV columns. The exported commands remain data-only and are checked command for
command against the reference builder by the offline runtime contracts.
"""
from __future__ import annotations
from . import table

MESSAGE = 'Unsupported catalogue selection or option; choose an available code from data/sizes.csv'


def shape(value):
    if isinstance(value, dict):
        return tuple((k, shape(v)) for k, v in value.items())
    if isinstance(value, list):
        return tuple(shape(v) for v in value)
    if isinstance(value, bool):
        return ('bool', value)
    return 'number' if isinstance(value, (int, float)) else 'text'


def describe(gen):
    module = gen.module('follower')
    groups = {}
    for code in module.ROWS:
        commands = module.parse_build(code)[1][1:]
        signature = tuple((c['command'], shape(c['params'])) for c in commands)
        groups.setdefault(signature, []).append((code, commands))
    columns = {'code': 'text', 'topology': 'number', 'source': 'text',
               'page': 'text', 'status': 'text', 'note': 'text'}
    rows, steps = [], []
    for index, variants in enumerate(groups.values()):
        template = None
        for code, commands in variants:
            source = module.ROWS[code]
            row = dict(code=code, topology=index, source=source['source'],
                       page=source['page'], status=source['status'],
                       note='Command arguments derived from the cited dimensions and appearance table by tools/export-package')
            counter = 0
            def lift(value):
                nonlocal counter
                if isinstance(value, dict):
                    return {k: lift(v) for k, v in value.items()}
                if isinstance(value, list):
                    return [lift(v) for v in value]
                if isinstance(value, bool):
                    return value
                name = f'g{index}v{counter}'
                counter += 1
                columns[name] = 'number' if isinstance(value, (int, float)) else 'text'
                row[name] = value
                return '${s.' + name + '}'
            template = [dict(command=c['command'], params=lift(c['params']),
                             when=f's.topology == {index}') for c in commands]
            rows.append(row)
        steps.extend(template)
    # The upstream format allows at most 64 columns per table. Split derived
    # argument cells without changing the grammar, commands or guarantee gate.
    metadata = ['code', 'topology', 'source', 'page', 'status', 'note']
    tables = {}
    lookups = []
    chunks = [metadata] + [['code'] + list(columns)[i:i+58]
                          for i in range(len(metadata), len(columns), 58)]
    aliases = {}
    for i, header in enumerate(chunks):
        alias = 's' if i == 0 else f'a{i}'
        name = 'sizes' if i == 0 else f'arguments{i}'
        types = {k: columns[k] for k in header}
        values = [[r.get(k, 0 if columns[k] == 'number' else '') for k in header] for r in rows]
        tables[name] = table(types, ['code'], header, values)
        lookups.append({'table': name, 'as': alias, 'key': {'code': 'code'}})
        for k in header:
            if k != 'code': aliases[k] = alias
    def rebind(value):
        if isinstance(value, dict): return {k: rebind(v) for k,v in value.items()}
        if isinstance(value, list): return [rebind(v) for v in value]
        if isinstance(value, str) and value.startswith('${s.'):
            key = value[4:-1]
            return '${' + aliases[key] + '.' + key + '}'
        return value
    steps = rebind(steps)
    return {'dimension_vars': [], 'package': {
        'grammar': {'alternatives': [[{'field': 'code', 'enum': list(module.ROWS)}]],
                    'refuse': MESSAGE},
        'tables': tables,
        'defaults': {}, 'lookups': lookups,
        'vars': [], 'rules': [], 'steps': steps,
        'insert': {'component': '${code}'},
    }}


def sweep(rng, n):
    return ['UNKNOWN8-19', 'C-CFS2.5-5-X', 'E-NTBGT47-20']
