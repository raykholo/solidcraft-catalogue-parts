#!/usr/bin/env python3
"""Python vs independently resolved table/configuration geometry, spec and refusals."""
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4]))
from runtime.parametric import kit
from runtime import registry
from runtime.parametric import subst

G = registry.Generator(HERE.parent)
p = G.module('pulley')
model = G.module('model')


def from_result(runner, result, code):
    props, params = result['properties'], result['parameters']
    dims = {}
    for key, value in params.items():
        if not key.startswith('ordering_'):
            dims[key] = float(value.split()[0]) if value != 'bore' else float(params['bore'].split()[0])
    return p.Pulley(props['part_number'], props['type_name'], props['profile'], int(props['teeth']),
                    props['width'], props['shape'], props['spec'], dims['bore'], props['family'],
                    props['base_material'], props['surface'], dims,
                    [{'source':'S648-S671', 'page':'07-009 to 07-032'}])


class Runner(kit.Runner):
    def python_message(self, code):
        try:
            p.parse(code)
            return 'accepted'
        except ValueError as error:
            return str(error)

    def spec_check(self, part, host_sc, out, body):
        check = self.gen.module('check')
        original = check.run_measure
        def remap(sc, cmds, directory, name):
            result = original(sc, [{'command':'inspect.measure', 'params':{}}], directory, name+'.names')[0]
            names = [b['name'] for b in result['bodies']]
            core = next((n for n in names if n.endswith(model.BODY)), body)
            bush = next((n for n in names if 'Keyless bushing' in n), model.BUSH)
            updated = subst(subst(cmds, model.BODY, core), model.BUSH, bush)
            # The checker receives actual measurements with the model's semantic
            # names restored; no numbers or measured geometry are changed.
            replies = original(sc, updated, directory, name)
            for reply in replies:
                if isinstance(reply, dict) and 'bodies' in reply:
                    for b in reply['bodies']:
                        if b['name'] == core: b['name'] = model.BODY
                        elif b['name'] == bush: b['name'] = model.BUSH
            return replies
        check.run_measure = remap
        try:
            result = check.check(part, str(host_sc), str(out))
        finally:
            check.run_measure = original
        return {'rows':len(result.rows), 'failed':[r[1] for r in result.rows if not r[0]]}


if __name__ == '__main__':
    kit.Runner = Runner
    kit.main(kit.Gen('misumi.pulley.timing-pulley', 'E-HTPA14S2M040-A-H3', HERE/'timing-pulley',
                    'timing-pulley.sc', from_result,
                    rebuilds=[('E-HTPA40S5M150-B-H12', 'bore', '13 mm', 'E-HTPA40S5M150-B-H13')],
                    free_param='bore', free_value='13 mm'))
