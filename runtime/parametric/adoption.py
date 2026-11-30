"""Host adoption proofs appended after the existing complete faithfulness sweep."""
import json
import tempfile
import tomllib
from pathlib import Path

from runtime import registry, sc
from runtime.parametric import cli, measure
from runtime.parametric.capabilities import supports_thread_parameter, supports_feature_pattern_names, supports_thread_expression
from runtime.parametric.links import resolve
from runtime.parametric.results import measurement

THREAD_NEEDS = 'SolidCraft #23604'
SFJ_THREAD_NEEDS = ('SolidCraft: a hole thread designation computed from a length parameter '
                    "(e.g. 'M' + number(m_left / 1 mm)); #23604 takes a literal or a text parameter name only, "
                    'and the SFJ resolve script sets the numeric m_left/m_right')
PATTERN_NEEDS = ("SolidCraft: body_name_template on a feature pattern with body_name_start, "
                 "so the seed is Block 1 and copies Block 2..n "
                 "(upstream PR being opened; #23605 covers body patterns only, "
                 "{i} from 1, original unchanged)")

PATTERN_WHAT = ('feature-pattern copies are named Body<N>, not Block 1..n: the spec check reads '
                'the blocks by position (the harness renames them)')


def conditional_blocked(rows, thread, pattern, guideway, thread_needs=THREAD_NEEDS):
    # Native feature-pattern names eliminate the legacy name adapter.
    out, named = [], False
    for row in rows:
        what = row['what'].lower()
        if 'thread' in what and ('designation' in what or 'one thread feature per' in what):
            if not thread:
                out.append(dict(what='thread designation from a parameter', needs=thread_needs))
        elif guideway and 'python names:' in what:
            continue
        elif guideway and 'feature-pattern copies' in what:
            if not named and not pattern:
                out.append(dict(row, needs=PATTERN_NEEDS))
                named = True
        else:
            out.append(row)
    if guideway and not named and not pattern:
        out.append(dict(what=PATTERN_WHAT, needs=PATTERN_NEEDS))
    return out


def run(commands, source=None, save=None):
    replies, error = cli(commands, src=source, save=save)
    if error:
        raise ValueError(str(error))
    return replies


def c(command, **params):
    return dict(command=command, params=params)


def threads(path):
    return sorted(t['designation'] for t in run([c('model.threads')], path)[0]['threads'])


def assertion(label, expected, actual, reference):
    # Keep evidence in the report and make a failed non-geometric assertion an
    # error measurement, which the unchanged verdict rejects.
    return dict(label=label, direct=reference,
                changed=reference if expected == actual else {'error': 'assertion failed'},
                expected=expected, actual=actual)


def source_part(model, resolved, path):
    commands = [c('config.activate', row=resolved['configuration'])]
    if resolved.get('parameters'):
        commands.append(c('parameters.change', changes=resolved['parameters']))
    run(commands, model, path)


def configuration_changes(before, after):
    """All differing columns in one atomic edit, with a reversible column set."""
    if before.keys() != after.keys():
        raise ValueError('paired configurations have different parameter columns')
    return {name: value for name, value in after.items() if value != before[name]}


def thread_fixtures(generator, package, plan):
    """Pair valid codes with the same feature layout, preserving every thread group."""
    candidates = []
    codes = [line.code for line in generator.codes() if line.valid]
    source_codes = list(codes)
    if generator.id == 'misumi.hnt.t-nut':
        # HNT configuration keys are the canonical type-thread ordering codes.
        source_codes += list(plan['rows'])
    if generator.id.startswith('hiwin.'):
        # Some rail thread sizes have only one representative in codes.txt.
        # Keep those target cases, deriving additional valid smaller codes from
        # the package's own size column rather than inventing thread/bore values.
        import re
        sizes = {row['parameters']['size'] for row in plan['rows'].values()}
        source_codes += [re.sub(r'^((?:EG|HG|RG)[HWR])[0-9]+', lambda m: m[1] + size, code)
                         for code in codes for size in sorted(sizes)]
    if generator.id == 'misumi.sfj.shaft':
        source_codes += list(plan['rows'])
    for code in dict.fromkeys(source_codes):
        try:
            if code not in codes:
                generator.build(code, **({"appearance": False} if generator.id.startswith("hiwin.") else {}))  # validate without a host
            resolved = resolve(package, code)
        except ValueError:
            if code in codes:
                raise
            continue
        row = plan['rows'][code if generator.id == 'misumi.sfj.shaft' else resolved['configuration']]
        values = {**row['parameters'], **resolved.get('parameters', {})}
        for parameter, size in row['threads'].items():
            candidates.append(dict(code=code, listed=code in codes, resolved=resolved, parameter=parameter,
                                   size=float(size[1:]), designation=size,
                                   values=values, suppressed=row['suppressed']))
    fixtures, used = [], set()
    for target in sorted(candidates, key=lambda c: (c['size'], c['code'], c['parameter']), reverse=True):
        parameter = target['parameter']
        if not target['listed'] or parameter in used:
            continue
        smaller = [c for c in candidates if c['parameter'] == parameter and c['size'] < target['size']
                   and c['suppressed'] == target['suppressed']]
        if not smaller:
            continue
        source = min(smaller, key=lambda c: (c['size'], c['code']))
        fixtures.append(dict(parameter=parameter, source=source, target=target,
                             forward=configuration_changes(source['values'], target['values']),
                             backward=configuration_changes(target['values'], source['values'])))
        used.add(parameter)
    # Exactly the groups exercised before this fix: a listed target and some
    # smaller catalogue size. Do not silently lose a previously recorded group.
    required = {c['parameter'] for c in candidates if c['listed'] and any(
        c['parameter'] in row['threads'] and float(row['threads'][c['parameter']][1:]) < c['size']
        for row in plan['rows'].values())}
    if not fixtures or used != required:
        raise ValueError(f'missing valid-code thread-size pair for {sorted(required - used)}')
    return fixtures


def sfj_thread_plan(generator, package):
    # Resolve valid catalogue codes; pair by diameter and active end/step layout.
    rows = {}
    import re
    codes = [line.code for line in generator.codes() if line.valid]
    alternatives = list(codes)
    from importlib import import_module
    build = import_module('vendors.misumi.sfj.shaft.parametric.build')
    for code in codes:
        for size in sorted(set(build.L_SHAFT + build.R_SHAFT + build.L_STEP + build.R_STEP)):
            for end in ('M', 'N'):
                candidate = re.sub(rf'-{end}[0-9]+(?:\.[0-9]+)?', f'-{end}{size:g}', code)
                try:
                    generator.build(candidate)
                except ValueError:
                    continue
                alternatives.append(candidate)
    for code in dict.fromkeys(alternatives):
        resolved = resolve(package, code)
        values = resolved['parameters']
        active = {p: f"M{float(values[p].split()[0]):g}" for p in ('m_left', 'm_right')
                  if float(values[p].split()[0]) > 0}
        layout = [p for p in ('F', 'T', 'm_left', 'm_right')
                  if float(values[p].split()[0]) > 0]
        rows[code] = dict(parameters=values, threads=active,
                                suppressed=[resolved['configuration'], *layout])
    return dict(rows=rows)

def hole_threads(path):
    return sorted((t['designation'], tuple(round(v, 6) for v in t['axis_point']))
                  for t in run([c('model.threads')], path)[0]['threads'])


def thread_spec(generator, part, path, work):
    if generator.id.startswith('hiwin.'):
        from runtime.parametric.guideway import check_part
        return check_part(generator.module('check'), part, path, work, True)
    module = generator.module('check')
    original = module.run_measure
    if generator.id == 'misumi.sfj.shaft':
        names = run([c('inspect.measure')], path)[0]['bodies']
        body = names[0]['name']
        def adapted(source, commands, out, name):
            commands = [dict(command=x['command'], params={**x['params'], 'body': body})
                        if x['command'] == 'model.faces' else x for x in commands]
            commands = [c('document.metadata') if x['command'] == 'component.metadata' else x for x in commands]
            return original(source, commands, out, name)
        module.run_measure = adapted
    try:
        result = module.check(part, path, str(work))
    finally:
        module.run_measure = original
    if not result.rows or any(not row[0] for row in result.rows):
        raise ValueError(f'spec check failed: {result.rows}')
    return [(row[0], row[1]) for row in result.rows]


def thread_rows(generator, package, model, work):
    plan = sfj_thread_plan(generator, package) if generator.id == 'misumi.sfj.shaft' else json.loads((package / 'thread-plan.json').read_text())
    rows = []
    for i, fixture in enumerate(thread_fixtures(generator, package, plan)):
        parameter = fixture['parameter']
        source, target = fixture['source'], fixture['target']
        initial, larger, restored = (work / f'{i}-{tag}.sc' for tag in ('initial', 'larger', 'restored'))
        source_part(model, source['resolved'], initial)
        initial_threads = threads(initial)
        run([c('parameters.change', changes=fixture['forward'])], initial, larger)
        larger_threads = threads(larger)
        run([c('parameters.change', changes=fixture['backward'])], larger, restored)
        for tag, before, after, rebuilt, previous_threads in (
                ('larger', source, target, larger, initial_threads),
                ('restored', target, source, restored, larger_threads)):
            code = after['code']
            fresh = work / f'{i}-{tag}-fresh.sc'
            source_part(model, after['resolved'], fresh)
            options = {'appearance': False} if generator.id.startswith('hiwin.') else {}
            part, commands = generator.build(code, **options)
            python, _ = sc.run_script(commands, str(work), f'{i}-{tag}-python')
            changed = measurement(measure(rebuilt, work, f'{i}-{tag}-changed', threads=False))
            label = f"thread edit: {parameter} {before['designation']} -> {after['designation']} vs {code}"
            if generator.id == 'misumi.sfj.shaft':
                for path in (rebuilt, fresh):
                    run([c('document.metadata.set', values={'part_number': code})], path, path)
            changed_spec = thread_spec(generator, part, rebuilt, work) if generator.id == 'misumi.sfj.shaft' else None
            designations = hole_threads if generator.id == 'misumi.sfj.shaft' else threads
            for reference, path in (('fresh parametric', fresh), ('Python', python)):
                direct = measurement(measure(path, work, f'{i}-{tag}-{reference}', threads=False))
                rows.append(dict(label=f'{label} ({reference})', direct=direct, changed=changed))
                rows.append(assertion(f'{label} designations vs {reference}', designations(path), designations(rebuilt), changed))
                if generator.id == 'misumi.sfj.shaft':
                    rows.append(assertion(f'{label} spec vs {reference}', thread_spec(generator, part, path, work), changed_spec, changed))
            rows.append(assertion(f'{label} follows parameter', True, previous_threads != threads(rebuilt), changed))
            rows.append(assertion(f'{label} designations vs Python', threads(python), threads(rebuilt), changed))
    return rows


def body_threads(path):
    replies = run([c('inspect.measure'), c('model.threads')], path)
    result = {b['name']: [] for b in replies[0]['bodies']}
    for thread in replies[1]['threads']:
        result.setdefault(thread['body'], []).append(thread['designation'])
    return {name: sorted(values) for name, values in sorted(result.items())}


def pattern_rows(generator, package, model, work):
    """Edit a saved set through grow/shrink/regrow, using native names throughout."""
    import re
    from runtime.parametric.guideway import check_part
    code = next(line.code for line in generator.codes() if line.valid and '2R' in line.code)
    current = work / 'pattern-start.sc'
    source_part(model, resolve(package, code), current)
    rows = []
    for index, count in enumerate((3, 1, 2)):
        target = re.sub(r'2R', f'{count}R', code, count=1)
        resolved = resolve(package, target)
        rebuilt, fresh = (work / f'pattern-{index}-{tag}.sc' for tag in ('rebuilt', 'fresh'))
        run([c('parameters.change', changes={'blocks': str(count)}),
             c('document.metadata.set', values={'part_number': target})], current, rebuilt)
        source_part(model, resolved, fresh)
        run([c('document.metadata.set', values={'part_number': target})], fresh, fresh)
        part, commands = generator.build(target, appearance=False)
        python, _ = sc.run_script(commands, str(work), f'pattern-{index}-python')
        changed = measurement(measure(rebuilt, work, f'pattern-{index}-changed', threads=False))
        changed_names = body_threads(rebuilt)
        changed_spec = check_part(generator.module('check'), part, rebuilt, work, True)
        for label, path in (('fresh parametric', fresh), ('Python', python)):
            reference = measurement(measure(path, work, f'pattern-{index}-{label}', threads=False))
            prefix = f'pattern count {count} vs {target} ({label})'
            rows.append(dict(label=prefix, direct=reference, changed=changed))
            rows.append(assertion(prefix + ' names and per-body threads', body_threads(path), changed_names, changed))
            rows.append(assertion(prefix + ' spec check', check_part(generator.module('check'), part, path, work, True), changed_spec, changed))
        rows.append(assertion(f'pattern count {count} native names',
                              sorted(['Rail'] + [f'Block {i}' for i in range(1, count + 1)]),
                              sorted(changed_names), changed))
        current = rebuilt
    return rows


def check(generator_dir, outdir):
    generator = registry.Generator(Path(generator_dir).resolve())
    package = next(p.parent for p in (generator.dir / 'parametric').glob('*/generator.toml'))
    manifest = tomllib.loads((package / 'generator.toml').read_text())
    model = package / manifest['model']
    result_path = Path(outdir) / 'faithfulness.json'
    result = json.loads(result_path.read_text())
    thread, pattern = supports_thread_parameter(), supports_feature_pattern_names()
    guideway = generator.id.startswith('hiwin.')
    expression = supports_thread_expression()
    result['capabilities'] = dict(thread_parameter=thread, thread_expression=expression, feature_pattern_names=pattern)
    print(f'{generator.id}: thread_parameter={thread}, feature_pattern_names={pattern}, thread_expression={expression}')
    # SFJ needs the independently probed computed designation contract.
    adopted_thread = expression if generator.id == 'misumi.sfj.shaft' else thread
    needs = SFJ_THREAD_NEEDS if thread and not adopted_thread else THREAD_NEEDS
    result['blocked'] = conditional_blocked(result['blocked'], adopted_thread, pattern, guideway, needs)
    if adopted_thread:
        with tempfile.TemporaryDirectory() as temporary:
            try:
                result['rebuild'].extend(thread_rows(generator, package, model, Path(temporary)))
            except Exception as error:
                result['rebuild'].append(dict(label='thread adoption', direct={'error': str(error)}, changed={'error': str(error)}))
    if guideway and pattern:
        with tempfile.TemporaryDirectory() as temporary:
            try:
                result['rebuild'].extend(pattern_rows(generator, package, model, Path(temporary)))
            except Exception as error:
                result['rebuild'].append(dict(label='feature pattern names', direct={'error': str(error)}, changed={'error': str(error)}))
    result_path.write_text(json.dumps(result, indent=1))


if __name__ == '__main__':
    import sys
    check(sys.argv[1], sys.argv[2])
