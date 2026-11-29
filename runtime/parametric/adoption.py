"""Host adoption proofs appended after the existing complete faithfulness sweep."""
import json
import tempfile
import tomllib
from pathlib import Path

from runtime import registry, sc
from runtime.parametric import cli, measure
from runtime.parametric.capabilities import supports_thread_parameter, supports_body_name_template
from runtime.parametric.links import resolve
from runtime.parametric.results import measurement

THREAD_NEEDS = 'SolidCraft #23604 (merged, next release)'
PATTERN_NEEDS = 'SolidCraft #23605 body_name_template (merged, next release)'


def conditional_blocked(rows, thread, pattern, guideway):
    out = []
    for row in rows:
        what = row['what'].lower()
        if 'thread' in what and ('designation' in what or 'one thread feature per' in what):
            if not thread:
                out.append(dict(what='thread designation from a parameter', needs=THREAD_NEEDS))
        elif guideway and 'feature-pattern copies' in what:
            if not pattern:
                out.append(dict(what='feature-pattern copies are named Body<N>', needs=PATTERN_NEEDS))
        else:
            out.append(row)
    if guideway and pattern:
        out.append(dict(what='Python names: Block 1 (original), Block 2 (first copy); '
                             'template names: Block (original), Block 1 (first copy)',
                        needs='A template index offset or an expression for copy names'))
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
    if generator.id == 'misumi.sfj.shaft':
        code = 'E-PSFGZ12-200-M6-N8-SC10'
        fixtures = [(code, 'm_left', '5 mm', '6 mm')]
    else:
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


def pattern_rows(generator, package, model, work):
    # Use an existing valid multi-block code. Length and all dimensions stay fixed.
    code = next(line.code for line in generator.codes() if line.valid and '2R' in line.code)
    resolved = resolve(package, code)
    current = work / 'pattern-start.sc'
    source_part(model, resolved, current)
    rows = []
    for index, count in enumerate((3, 1, 3)):
        changed = work / f'pattern-{index}.sc'
        run([c('parameters.change', changes={'blocks': str(count)})], current, changed)
        replies = run([c('inspect.measure')], changed)
        names = sorted(b['name'] for b in replies[0]['bodies'])
        expected = sorted(['Rail', 'Block'] + [f'Block {i}' for i in range(1, count)])
        reference = measurement(measure(changed, work, f'pattern-names-{index}', threads=False))
        rows.append(assertion(f'pattern names: grow/shrink/regrow {count}', expected, names, reference))
        # Geometry remains subject to the same strict verdict on each count edit.
        direct = work / f'pattern-direct-{index}.sc'
        source_part(model, dict(resolved, parameters={**resolved.get('parameters', {}), 'blocks': str(count)}), direct)
        rows.append(dict(label=f'pattern count edit {count} vs fresh',
                         direct=measurement(measure(direct, work, f'pattern-direct-{index}', threads=False)),
                         changed=measurement(measure(changed, work, f'pattern-changed-{index}', threads=False))))
        current = changed
    return rows


def check(generator_dir, outdir):
    generator = registry.Generator(Path(generator_dir).resolve())
    package = next(p.parent for p in (generator.dir / 'parametric').glob('*/generator.toml'))
    manifest = tomllib.loads((package / 'generator.toml').read_text())
    model = package / manifest['model']
    result_path = Path(outdir) / 'faithfulness.json'
    result = json.loads(result_path.read_text())
    thread, pattern = supports_thread_parameter(), supports_body_name_template()
    guideway = generator.id.startswith('hiwin.')
    result['capabilities'] = dict(thread_parameter=thread, body_name_template=pattern)
    print(f'{generator.id}: thread_parameter={thread}, body_name_template={pattern}')
    result['blocked'] = conditional_blocked(result['blocked'], thread, pattern, guideway)
    with tempfile.TemporaryDirectory() as temporary:
        for enabled, label, proof in ((thread, 'thread adoption', thread_rows),
                                      (guideway and pattern, 'pattern adoption', pattern_rows)):
            if not enabled:
                continue
            try:
                result['rebuild'].extend(proof(generator, package, model, Path(temporary)))
            except Exception as error:
                result['rebuild'].append(dict(label=label, direct={'error': str(error)}, changed={'error': str(error)}))
    result_path.write_text(json.dumps(result, indent=1))


if __name__ == '__main__':
    import sys
    check(sys.argv[1], sys.argv[2])
