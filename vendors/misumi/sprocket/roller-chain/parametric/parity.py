"""Compare table-backed Rhai count refusals with Python, without CAD execution.

First run build.py --tables-only --out DIR. This checks resolver fields;
engine no-template messages and geometric faithfulness require host checks.
"""
import argparse
import importlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))
from runtime.parametric import rhai
chain = importlib.import_module('vendors.misumi.sprocket.roller-chain.src.chain')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('packages', type=Path)
    args = ap.parse_args()
    tested = 0
    for family in ('C-CHE', 'C-CHEL', 'C-CHET', 'E-JNT-L', 'E-JNT-T'):
        for number in (*chain.CHAINS, '50', '60'):
            joint = family.startswith('E-JNT')
            for count in ([None] if joint else [0, 1, 4, 5, 80, 96, 120, 160, 240, 9998, 10000]):
                code = family + number + ('' if joint else '-' + str(count))
                fields = {'number': number}
                if not joint:
                    fields['links'] = str(count)
                actual = rhai(args.packages / family.lower(), 'resolve', fields)
                try:
                    part = chain.parse(code)
                except chain.CodeError as exc:
                    assert actual.get('ok') is False, (code, actual)
                    assert actual.get('reason') == 'invalid', (code, actual)
                    assert actual.get('message') == str(exc), (code, str(exc), actual)
                else:
                    assert actual.get('ok'), (code, actual)
                    assert actual['value'] == {'configuration': number, 'parameters': {'links': part.links}}, (code, actual)
                tested += 1
    print(f'{tested} resolver cases passed')


if __name__ == '__main__':
    main()
