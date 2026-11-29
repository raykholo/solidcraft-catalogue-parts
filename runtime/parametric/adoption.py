"""Host adoption proofs appended after the existing complete faithfulness sweep."""
import json
import tempfile
import tomllib
from pathlib import Path

from runtime import registry, sc
from runtime.parametric import cli, measure
from runtime.parametric.capabilities import supports_thread_parameter, supports_feature_pattern_names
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


def thread_rows(generator, package, model, work):
    plan = json.loads((package / 'thread-plan.json').read_text())
    fixtures = []
    used = set()
    # Prefer the largest designation available in codes.txt so that a smaller
    # catalogue size also fits its host face during the intermediate edit.
    candidates = []
    for line in generator.codes():
        if not line.valid:
            continue
        result = resolve(package, line.code)
        for parameter, size in plan.get(result['configuration'], {}).items():
            candidates.append((float(size[1:]), line.code, parameter, size))
    for _, code, parameter, size in sorted(candidates, reverse=True):
        if parameter in used:
            continue
        alternatives = {r[parameter] for r in plan.values() if parameter in r}
        smaller = sorted((s for s in alternatives if float(s[1:]) < float(size[1:])), key=lambda s: float(s[1:]))
        if smaller:
            fixtures.append((code, parameter, smaller[0], size))
            used.add(parameter)
    if not fixtures:
        raise ValueError('no active catalogue thread-size rebuild fixture')
    rows = []
    for i, (code, parameter, before, after) in enumerate(fixtures):
        resolved = resolve(package, code)
        fresh, initial, rebuilt = (work / f'{i}-{tag}.sc' for tag in ('fresh', 'initial', 'rebuilt'))
        source_part(model, resolved, fresh)
        run([c('parameters.change', changes={parameter: before})], fresh, initial)
        before_threads = threads(initial)
        run([c('parameters.change', changes={parameter: after})], initial, rebuilt)
        options = {'appearance': False} if generator.id.startswith('hiwin.') else {}
        _, commands = generator.build(code, **options)
        python, _ = sc.run_script(commands, str(work), f'{i}-python')
        changed = measurement(measure(rebuilt, work, f'{i}-changed', threads=False))
        for label, path in (('fresh parametric', fresh), ('Python', python)):
            direct = measurement(measure(path, work, f'{i}-{label}', threads=False))
            rows.append(dict(label=f'thread edit: {parameter} {before} -> {after} vs {code} ({label})',
                             direct=direct, changed=changed))
        rows.append(assertion(f'thread edit: {parameter} follows parameter', True, before_threads != threads(rebuilt), changed))
        rows.append(assertion(f'thread edit: {parameter} designations vs Python', threads(python), threads(rebuilt), changed))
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
    result['capabilities'] = dict(thread_parameter=thread, feature_pattern_names=pattern)
    print(f'{generator.id}: thread_parameter={thread}, feature_pattern_names={pattern}')
    # SFJ retains per-size holes: resolve has no host-specific text-size contract.
    adopted_thread = thread and generator.id != 'misumi.sfj.shaft'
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
