"""Offline cylinder command-stream regression; never invokes SolidCraft."""
import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
FAMILIES = sorted(Path(__file__).parent.glob('*/parametric/build.py'))
sys.path.insert(0, str(ROOT))


def check(builder):
    spec = importlib.util.spec_from_file_location('cylinder_builder', builder)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    from runtime.parametric import kit
    stages = []

    def emit(commands, **kwargs):
        stages.append(commands)
        if len(stages) == 1:
            return [{'feature': f'feature-{i}'} for i in range(len(commands))]
        return []

    with tempfile.TemporaryDirectory(dir=ROOT / '.lane') as work:
        module.PKG = Path(work) / 'package'
        # Exercise the real two-stage builder and capture its emitted commands.
        with patch.object(kit, 'cli_or_exit', side_effect=emit), \
             patch.object(kit, 'cli', return_value=([], None)), \
             patch.object(tempfile, 'tempdir', work):
            module.build()
        geometry, configuration = stages
        ids = kit.feature_ids(geometry, [{'feature': f'feature-{i}'}
                                        for i in range(len(geometry))])
        configured = configuration[0]['params']['features']
        assert len(configured) == len(set(configured))
        rules = next(c['params']['rules'] for c in configuration if c['command'] == 'config.rule')
        targets = {r['effect']['feature'] for r in rules}
        assert targets <= {ids[name] for name in configured}, targets
        rows = [c['params'] for c in configuration if c['command'] == 'config.row']
        for row in rows:
            values = row['values']
            assert {key[9:] for key in values if key.startswith('suppress:')} == set(configured)
            for i, name in enumerate(configured):
                assert values['suppress:' + name] == (values['param:off_' + str(i)] == '1')
        valid = invalid = 0
        for line in (builder.parents[1] / 'codes.txt').read_text().splitlines():
            code = line.split('#', 1)[0].strip()
            if not code:
                continue
            if code.startswith('!'):
                try:
                    module.parse(code[1:].strip())
                except ValueError as error:
                    assert str(error)
                    invalid += 1
                else:
                    raise AssertionError('accepted invalid code: ' + code)
            else:
                assert module.commands(module.parse(code))
                valid += 1
        print(f'{builder.parents[1].name}: {len(targets)} rule targets, {len(rows)} rows; {valid} builds, {invalid} refusals', flush=True)


if __name__ == '__main__':
    if len(sys.argv) == 2:
        check(Path(sys.argv[1]))
    else:
        for builder in FAMILIES:
            subprocess.run([sys.executable, __file__, str(builder)], check=True)
