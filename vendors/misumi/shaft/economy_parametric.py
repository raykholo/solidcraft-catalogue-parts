"""Parametric form of the Economy stepped and grooved linear shafts, shared by the folders' parametric/ builders.

One native model per folder, driven by user parameters. `run_codes` resolves every codes.txt code through the package's
Rhai script, inserts the resulting configuration and compares it with the Python part.
"""
from pathlib import Path
import argparse
import importlib
import json
import shutil
from runtime.table import read_csv

PACKAGE_FILES = ('generator.toml', 'generator.rhai')


def tap_sizes(folder):
    sizes = set()
    for row in read_csv(Path(folder) / 'data/sizes.csv'):
        for column in ('M', 'N'):
            sizes.update(float(v) for v in str(row.get(column, '')).split('|') if v)
    return sorted(sizes)


def model(folder, ring):
    cmds, columns, features, conditions = [], [], [], {}

    def add(command, **params):
        cmds.append({'command': command, 'params': params})

    def param(name, value, unit='mm'):
        columns.append(name)
        add('parameters.add', name=name, expression=str(value), unit=unit)

    def unit(name, condition, body):
        body()
        features.append(name)
        conditions[name] = condition
        add('timeline.suppress', feature=name, suppressed=True)

    def is_on(name):
        return {'type': 'parameter', 'parameter': name, 'operator': 'eq', 'expression': '1'}

    add('component.create', name='Shaft')
    param('raw', "'E-SFAR8-100'" if ring else "'E-SFAJ8-100-F5-P6-T5'", 'text')
    param('d_main', 8)
    param('len_l', 100)
    if ring:
        param('groove_n', 3)
        param('groove_w', 0.9)
        param('groove_d', 7)
    else:
        param('d_step', 6)
        param('len_f', 5)
        param('len_t', 5)
        param('t_on', 0, '')
        for side in ('tl', 'tr'):
            param(side + '_on', 0, '')
            param(side + '_m', 3)
            param(side + '_depth', 6)
    add('solid.cylinder', diameter='d_main', height='len_l', base=[0, 0, 0], axis='X', operation='new', body_name='Shaft', name='Body')
    if ring:
        for name, start, end in (('Left groove', 'groove_n', 'groove_n + groove_w'),
                                 ('Right groove', 'len_l - groove_n - groove_w', 'len_l - groove_n')):
            add('sketch.create', plane='XY', name=name + ' sketch')
            add('sketch.line', closed=True, points=[[start, 'groove_d / 2'], [end, 'groove_d / 2'], [end, 'd_main'], [start, 'd_main']])
            add('sketch.finish')
            add('solid.revolve', axis='x', operation='cut', targets=['Shaft'], name=name)
    else:
        add('solid.cylinder', diameter='d_step', height='len_f', base=['-len_f', 0, 0], axis='X', operation='join', targets=['Shaft'], name='Left step')
        unit('Right step', is_on('t_on'), lambda: add('solid.cylinder', diameter='d_step', height='len_t', base=['len_l', 0, 0],
                                                      axis='X', operation='join', targets=['Shaft'], name='Right step'))
        for side, label, x in (('tl', 'left', '-len_f'), ('tr', 'right', 'len_l + len_t * t_on')):
            for size in tap_sizes(folder):
                name = f'Tap {label} M{size:g}'
                condition = {'type': 'all', 'conditions': [is_on(side + '_on'), {'type': 'parameter', 'parameter': side + '_m',
                                                                                 'operator': 'eq', 'expression': f'{size:g} mm'}]}
                unit(name, condition, lambda: add('solid.hole', position=[x, 0, 0], thread=f'M{size:g}', depth=side + '_depth',
                                                  targets=['Shaft'], name=name))
    return cmds, columns, features, conditions


def is_ring(folder):
    return all(r['form'] == 'R' for r in read_csv(Path(folder) / 'data/types.csv'))


def build(folder, package, build_model, out=None):
    """Write the package (tables, manifest, script) and its model into `package`."""
    if out is None:
        ap = argparse.ArgumentParser()
        ap.add_argument('--out', default=str(package.parent))
        out = ap.parse_args().out
    target = Path(out) / package.name
    target.mkdir(parents=True, exist_ok=True)
    if target.resolve() != package.resolve():
        for name in PACKAGE_FILES:
            shutil.copyfile(package / name, target / name)
    (target / 'tables').mkdir(exist_ok=True)
    for path in sorted((Path(folder) / 'data').glob('*.csv')):
        shutil.copyfile(path, target / 'tables' / path.name)
    cmds, columns, features, conditions = model(folder, is_ring(folder))

    def rules(ids):
        result = []
        for name, condition in conditions.items():
            for enable in (True, False):
                result.append({'id': name + str(enable), 'name': name + (' on' if enable else ' off'),
                               'condition': condition if enable else {'type': 'not', 'condition': condition},
                               'effect': {'type': 'drive_suppression', 'feature': ids[name], 'value': not enable}})
        return result
    build_model(target, 'shaft.sc', cmds, columns, features, [('base', {})], rules, 'base')


def parameters(s):
    """Expected bindings, used only by the parity checks, never by resolution."""
    def mm(v):
        return f'{v:g} mm'
    out = {'raw': "'" + s.code + "'", 'd_main': mm(s.D), 'len_l': mm(s.L)}
    if s.form == 'R':
        out.update(groove_n=mm(s.grooves[0][0]), groove_w=mm(s.grooves[0][1]), groove_d=mm(s.grooves[0][2]))
        return out
    right = s.form in ('H', 'J')
    out.update(d_step=mm(s.P), len_f=mm(s.F), t_on='1' if right else '0', tl_on='0', tr_on='0')
    if right:
        out['len_t'] = mm(s.T)
    for x, size, depth, label, _ in s.taps:
        side = 'tl' if label == 'Left tap' else 'tr'
        out.update({side + '_on': '1', side + '_m': mm(size), side + '_depth': mm(depth)})
    return out


def bindings_equal(a, b):
    if a.keys() != b.keys():
        return False
    return all(a[k] == b[k] if k == 'raw' else abs(float(a[k].split()[0]) - float(b[k].split()[0])) < 1e-9 for k in a)


def run_codes(folder, package, rebuild):
    """`rebuild` is (base code, length expression, code that spells the changed length)."""
    from runtime import fieldtemplate, registry, sc
    from runtime.parametric import cli, rhai, measure, spec_check
    from runtime.parametric.results import write_faithfulness
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--rhai-only', action='store_true')
    ap.add_argument('--only')
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    gen = registry.Generator(folder)
    shaft = gen.module('shaft')
    checker = gen.module('check')
    Shaft = importlib.import_module('vendors.misumi.shaft.economy_shaft').Shaft
    results = {'codes': [], 'refusals': [], 'parametric': []}
    failures, saved = [], {}

    def resolve(code):
        fields = fieldtemplate.load(package).match(code.upper())
        return rhai(package, 'resolve', fields[1] if fields else {'raw': code})

    def summary(rows):
        return {'rows': len(rows.rows), 'failed': [r[1] for r in rows.rows if not r[0]]}

    for i, line in enumerate(gen.codes()):
        code = line.code
        if a.only and code != a.only:
            continue
        try:
            s, cmds = shaft.parse_build(code)
            message = 'accepted'
        except ValueError as error:
            s, message = None, str(error)
        reply = resolve(code)
        if not line.valid:
            got = 'accepted' if reply.get('ok') else reply.get('message', str(reply))
            results['refusals'].append({'code': code, 'python': message, 'parametric': got})
            if s is not None or got != message:
                failures.append(f'{code}: refusal differs: {got} / {message}')
            continue
        if s is None or not reply.get('ok'):
            failures.append(f'{code}: not accepted by both: {message} / {reply}')
            continue
        value = reply['value']
        ps = Shaft(**value['properties']['shape'])
        if value['properties']['description'] != s.description:
            failures.append(code + ': description differs')
        if not bindings_equal(parameters(s), value['parameters']):
            failures.append(code + ': parameter bindings differ')
        if any(getattr(ps, k) != getattr(s, k) for k in ('code', 'form', 'D', 'L', 'F', 'P', 'T', 'M', 'N', 'segments', 'grooves', 'taps')):
            failures.append(code + ': resolved geometry differs')
        inverse = rhai(package, 'fields', 'base', value['parameters'])
        if not inverse.get('ok') or inverse['value'].get('raw') != code:
            failures.append(code + ': inverse mapping differs')
        if a.rhai_only:
            continue
        work = out / f'code-{i}'
        work.mkdir(exist_ok=True)
        py, _ = sc.run_script(cmds, str(work), 'python')
        row = {'code': code, 'python': measure(py, work, 'python'), 'python_spec': summary(checker.check(s, py, str(work)))}
        values = {'param:' + k: v for k, v in value['parameters'].items()}
        copy, host = work / 'model.sc', work / 'host.sc'
        _, error = cli([{'command': 'config.row', 'params': {'name': code, 'from': 'base', 'values': values}}],
                       src=package / 'shaft.sc', save=copy, workdir=work / 'row')
        if not error:
            _, error = cli([{'command': 'component.insert_design', 'params': {'path': str(copy), 'configuration': code, 'name': code}},
                            {'command': 'component.metadata.set', 'params': {'component': code, 'part_number': code,
                                                                             'description': ps.description, 'material': ps.row['material']}},
                            {'command': 'document.metadata.set', 'params': {'values': {'part_number': code, 'description': ps.description}}}],
                           save=host, workdir=work / 'insert')
        if error:
            row['parametric'] = {'error': str(error)}
        else:
            row['parametric'] = measure(host, work, 'parametric')
            row['parametric_spec'] = spec_check(checker, ps, host, work, 'Shaft', code)
            saved[code] = copy
        results['codes'].append(row)
    base, length, direct = rebuild
    if not a.rhai_only and base in saved:
        work = out / 'rebuild'
        work.mkdir(exist_ok=True)
        changed = work / 'changed.sc'
        _, error = cli([{'command': 'config.activate', 'params': {'row': base}},
                        {'command': 'parameters.change', 'params': {'name': 'len_l', 'expression': length}}],
                       src=saved[base], save=changed, workdir=work / 'edit')
        _, cmds = shaft.parse_build(direct)
        fresh, _ = sc.run_script(cmds, str(work), 'fresh')
        results['parametric'].append({'base': base, 'param': 'len_l', 'value': length, 'direct': direct,
                                      'direct_inserted': measure(fresh, work, 'fresh'),
                                      'changed': {'error': str(error)} if error else measure(changed, work, 'changed')})
    (out / 'parity.json').write_text(json.dumps({'failures': failures}, indent=2) + '\n')
    if not a.rhai_only:
        (out / 'results.json').write_text(json.dumps(results, indent=2) + '\n')
        write_faithfulness(out / 'results.json', out / 'faithfulness.json', gen.id, [], 'standard')
    if failures:
        raise SystemExit('\n'.join(failures))
