"""Five-topology faithfulness proof using the shared catalogue-check harness."""
import argparse
import importlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4]))
from runtime.parametric import cli
from runtime.parametric.harness import Harness, faithfulness, measure, table_row

chain = importlib.import_module('vendors.misumi.sprocket.roller-chain.src.chain')
FAMILIES = ('C-CHE', 'C-CHEL', 'C-CHET', 'E-JNT-L', 'E-JNT-T')


def family_of(code):
    return next(f for f in reversed(FAMILIES) if code.startswith(f))


def support_from(h, res, code):
    """Reconstruct check input from package tables and resolver output, never parse()."""
    number = res['configuration']
    attached = h.family != 'C-CHE'
    r = table_row(h.pkg, 'attachments' if attached else 'chains', number)
    if number == '16B':
        r['t'] = table_row(h.pkg, 'appearance', number)['t']
    if attached:
        try:
            base = table_row(h.pkg, 'chains', number)
        except KeyError:
            base = table_row(h.pkg, 'appearance', number)
        for key in ('roller', 'pin', 'height', 'inner'):
            r[key] = base.get(key, r['C'] if key == 'inner' else None)
    kind = ('joint-' if h.family.startswith('E-JNT') else '') + (h.family[-1] if attached else 'plain')
    return chain.Chain(code, number, res['parameters']['links'], kind, r)


class ChainHarness(Harness):
    def __init__(self, packages, family):
        self.family = family
        super().__init__(HERE.parent, packages / family.lower(), 'chain.sc', support_from,
                         extra_refusals=[], rebuild=[], blocked=[])
        codes = self.gen.codes()
        self.gen.codes = lambda: [c for c in codes if family_of(c.code) == family]

    def resolve(self, code):
        status, fields = super().resolve(code)
        if status[0] == 'ok':
            res = status[1]
            part = support_from(self, res, code)
            # The package geometry is separate from ordering metadata.
            res['properties'] = dict(part_number=code, description=part.description,
                                     material='Steel', surface='')
        return status, fields

    def spec_check(self, support, host_sc, out, body, tag):
        # This multi-body check uses the model's stable body names, not the code.
        return self.pycheck.check(support, str(host_sc), str(out))

    def rebuild_case(self, a, b, work):
        sa, _ = self.resolve(a)
        sb, _ = self.resolve(b)
        changed = work / 'changed.sc'
        commands = [
            {'command': 'config.activate', 'params': {'row': sa[1]['configuration']}},
            {'command': 'config.activate', 'params': {'row': sb[1]['configuration']}},
            {'command': 'parameters.change', 'params': {
                'name': 'links', 'expression': str(sb[1]['parameters']['links'])}},
        ]
        _, error = cli(commands, src=self.model, save=changed)
        row = {'from': a, 'to': b}
        if error:
            row['error'] = error
            return row
        row['changed'] = measure(changed, work, 'changed')
        direct, error = self.insert(b, sb[1], work, 'direct')
        row['direct'] = {'error': error} if error else measure(direct, work, 'direct')
        return row


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--packages', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    combined = {k: [] for k in ('codes', 'refusals', 'rebuild', 'roundtrip')}
    for family in FAMILIES:
        h = ChainHarness(args.packages, family)
        out = args.out / family.lower()
        result = h.run(out)
        # Exercise size switches in every topology and a free link count in the plain chain.
        a, b = (('C-CHE40-4', 'C-CHE80-6') if family == 'C-CHE' else
                (family + '40', family + '60') if family.startswith('E-JNT') else
                (family + '40-120', family + '60-80'))
        result['rebuild'].append(h.rebuild_case(a, b, out))
        (out / 'results.json').write_text(json.dumps(result, indent=1))
        for key in combined:
            combined[key].extend(result[key])
    (args.out / 'results.json').write_text(json.dumps(combined, indent=1))
    faithfulness(combined, 'misumi.sprocket.roller-chain', [
        {'what': 'native generator.parse over the five topology packages',
         'needs': 'a native parse sweep; this harness exercises field templates and Rhai directly'},
    ], args.out / 'faithfulness.json')


if __name__ == '__main__':
    main()
