"""Offline ordering-code, table and MGN command-stream regression checks."""
import hashlib
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[5]))
from runtime import registry
from runtime.parametric.package import Package


def main():
    root = Path(__file__).resolve().parents[1]
    gen = registry.find('MGN12H2R300Z0C')
    build = gen.module('build')
    for code, expected in json.loads((root/'src/mgn_commands.sha256.json').read_text()).items():
        actual = json.dumps(build.parse_build(code)[1], sort_keys=True).encode()
        assert hashlib.sha256(actual).hexdigest() == expected, code
    pkg = Package(root/'parametric/mg-rail-set')
    for line in (root/'codes.txt').read_text().splitlines():
        if not line.startswith(('MGW', '!MGW')): continue
        code = line.split()[0].lstrip('!')
        try: build.parse_build(code); accepted = True
        except ValueError as e:
            assert str(e)
            accepted = False
        assert accepted == (not line.startswith('!')), code
        assert pkg.parse(code)['ok'] == accepted, code
    print('PASS: MGN command bytes and MGW Python/Rhai fixtures')

if __name__ == '__main__': main()
