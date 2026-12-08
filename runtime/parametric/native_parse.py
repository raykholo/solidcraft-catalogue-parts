"""Sweep every declared code through the host's package loader and parser."""
import json
import subprocess
from functools import lru_cache
from pathlib import Path

from runtime import registry, sc
from runtime.parametric import cli
from runtime.parametric.links import resolve

BLOCKED = {"what": "SolidCraft's own generator.parse on every code",
           "needs": "SolidCraft with #23175 (generator packages)"}


SEPARATOR_EXAMPLES = {
    "misumi.hbl.bracket": "HBLTS5-",
    "misumi.hnt.t-nut": "HNTT5-",
    "misumi.lb.linear-bushing": "E-LBF20UU-",
    "misumi.scs.collar": "E-SCD12-",
    "misumi.shf.shaft-holder": "E-SHSTM8-25-",
    "misumi.sth.dowel-flanged-shaft-support": "E-STHWRBK12-",
    "misumi.sth.flanged-shaft-support": "E-STHRB8-",
    "misumi.sth.pilot-flanged-shaft-support": "E-STHWIRB8-",
}


def separator_dependency(generator_id):
    code = SEPARATOR_EXAMPLES.get(generator_id)
    if code is None:
        return None
    return {"what": f"a dangling separator (e.g. {code}) is refused",
            "needs": "SolidCraft #23175 at a22649b5 or later (a dangling separator makes the template miss)"}


@lru_cache(maxsize=1)
def supports_parse():
    reply = subprocess.run([sc.CLI, 'commands'], capture_output=True, text=True, check=True)
    def contains(value):
        if isinstance(value, str):
            return value == 'generator.parse'
        if isinstance(value, list):
            return any(contains(x) for x in value)
        if isinstance(value, dict):
            return any(contains(k) or contains(v) for k, v in value.items())
        return False
    return contains(json.loads(reply.stdout))


@lru_cache(maxsize=None)
def supports_separator_rule(package, valid_code, dangling_code):
    """Probe parsing behavior after supports_parse(), without reading a version.

    Parse the generator's own package: a host with the #23175 separator rule (a22649b5) does not
    read `dangling_code` (e.g. HBLTS5-) as a code. `valid_code` is the positive control, so a
    package or loading fault raises instead of becoming a false result.
    """
    codes = (valid_code, dangling_code)
    replies, error = cli([{"command": "generator.parse", "params": {
        "generator": str(package), "code": code}} for code in codes])
    if error or not replies or len(replies) != len(codes) or replies[0].get("ok") is not True:
        raise ValueError(f"separator capability probe failed: {error or replies}")
    if replies[1].get("ok") is True:
        return False
    if replies[1].get("ok") is not False or replies[1].get("reason") != "invalid":
        raise ValueError(f"separator capability probe returned an unexpected refusal: {replies[1]}")
    return True


def parse_row(package, line, refusals):
    row = {'code': line.code, 'valid': line.valid}
    try:
        if line.valid:
            own = resolve(package, line.code)
            row['expected'] = {k: own[k] for k in ('configuration', 'parameters')}
        else:
            row['expected'] = {'ok': False, 'message': refusals[line.code]}
    except Exception as error:
        row['expected'] = {'error': str(error)}
    # Still send every code if the reference resolver failed.
    try:
        replies, error = cli([{'command': 'generator.parse', 'params': {
            'generator': str(package.resolve()), 'code': line.code}}])
        reply = replies[0] if replies else {}
        if error:
            row['actual'] = {'error': error}
        elif line.valid and reply.get('ok') is True:
            row['actual'] = {'configuration': reply.get('configuration'), 'parameters': reply.get('parameters', {})}
        elif not line.valid and reply.get('ok') is False:
            row['actual'] = {'ok': False, 'message': reply.get('message')}
        else:
            row['actual'] = {'error': reply or 'missing reply'}
    except Exception as error:
        row['actual'] = {'error': str(error)}
    return row


def packages_of(generator_dir, packages=None):
    """The generator's packages: the one committed under parametric/, or every package in `packages`, a folder of
    packages built at CI time (one per topology, e.g. misumi.sprocket.roller-chain)."""
    found = sorted(p.parent for p in (Path(packages) if packages else generator_dir / 'parametric').glob('*/generator.toml'))
    if not found or (packages is None and len(found) != 1):
        raise ValueError(f"{generator_dir}: expected one committed package or a folder of built packages, found {found}")
    return found


def package_for(found, code):
    """One package takes every code; several packages are named after their code prefix (c-chel for C-CHEL...), and a
    code goes to the longest such prefix, valid or not, so a refusal comes from the package of its family."""
    if len(found) == 1:
        return found[0]
    named = [p for p in found if code.lower().startswith(p.name.lower())]
    if not named:
        raise ValueError(f"{code}: no package folder is a prefix of the code ({[p.name for p in found]})")
    return max(named, key=lambda p: len(p.name))


def check_parse(generator_dir, outdir, packages=None):
    generator_dir, outdir = Path(generator_dir).resolve(), Path(outdir)
    path = outdir / 'faithfulness.json'
    result = json.loads(path.read_text())
    dependency = separator_dependency(registry.Generator(generator_dir).id)
    if dependency is not None:
        # Remove stale entries too: offline-only hosts now use the corrected matcher.
        result['blocked'] = [row for row in result['blocked'] if row.get('what') != dependency['what']]
    native = supports_parse()
    # CI builders place multiple topology packages beside faithfulness.json.
    if packages is None and (outdir / 'packages').is_dir():
        packages = outdir / 'packages'
    found = packages_of(generator_dir, packages)
    if native and dependency is not None:
        valid = next(line.code for line in registry.Generator(generator_dir).codes() if line.valid)
        dangling = SEPARATOR_EXAMPLES[registry.Generator(generator_dir).id]
        if not supports_separator_rule(str(package_for(found, valid)), valid, dangling):
            result['blocked'].append(dependency)
    if not native:
        if BLOCKED not in result['blocked']:
            result['blocked'].append(dict(BLOCKED))
    else:
        refusals = {r['code'].lstrip('!'): r['python'] for r in result['rejects']}
        rows = [parse_row(package_for(found, line.code), line, refusals) for line in registry.Generator(generator_dir).codes()]
        result.setdefault('parse', []).extend(rows)
    path.write_text(json.dumps(result, indent=1))


if __name__ == '__main__':
    import sys
    check_parse(*sys.argv[1:4])   # GENERATOR_DIR OUTDIR [BUILT_PACKAGES_DIR]
