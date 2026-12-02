#!/usr/bin/env python3
"""Write resolver tables offline, or build the single expression-driven model."""
from __future__ import annotations
import argparse
import json
import os
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(ROOT))
from runtime import registry, sc
from runtime.parametric.build import Spec, Row, Unit
from runtime.parametric import build as shared
from runtime.parametric.process import run_build
from runtime.parametric.kit import write_csv

GEN = registry.Generator(HERE.parent)
p = GEN.module('pulley')
model = GEN.module('model')
catalog = GEN.module('catalog')
PKG = HERE / 'timing-pulley'
TEXT = {'ordering_type': 'HTPA', 'ordering_profile': 'S5M', 'ordering_width': '250', 'ordering_shape': 'B', 'ordering_spec': 'H'}


def write_package(pkg=PKG):
    for name, rows in catalog.tables().items():
        write_csv(pkg/'tables'/f'{name}.csv', list(rows[0]), [list(r.values()) for r in rows])
    sample = next(iter(catalog.tables()['geometry']))
    cols = [k for k in sample if k not in ('key', 'source', 'page', 'status')]
    write_csv(pkg/'tables/columns.csv', ['key', 'value', 'source', 'page', 'status'],
              [['geometry', '|'.join(cols), 'S648', '07-009', 'derived'],
               ['state', '|'.join(catalog.STATE), 'S648', '07-009', 'derived'],
               ['unitless', '|'.join(sorted(model.UNITLESS)), 'S648', '07-009', 'derived']] +
              [['exception_'+name, 'W'+row['p_exception_width'], row['source'], row['page'], 'derived']
               for name, row in p.DETAILS.items()])


def run(cmds, src=None, save=None, workdir=None):
    return run_build(cmds, src, save, workdir, executable=sc.CLI)


def spec():
    # This seed is a construction state, never an ordering-code result. Keep
    # dormant alternatives positive so stage 1 can create their features once.
    seed = p.parse('E-HTPA72S5M250-B-H12')
    vals = model.values(seed)
    vals.update(key_b=seed.dims['root_r'], key_t=seed.dims['e']/2,
                bush_d=seed.bore+2*seed.dims['root_r'], bush_h=seed.dims['shoulder'],
                head_d=seed.bore+4*seed.dims['root_r'], head_t=seed.dims['root_r'],
                sleeve_bore=seed.bore+seed.dims['root_r'])
    params = [(n, str(v), '' if n in model.UNITLESS else 'mm', 'Catalogue nominal or declared appearance parameter') for n, v in vals.items()]
    params += [(n, v, 'text', 'Ordering field for code round trips') for n, v in TEXT.items()]
    groups = list(model.units())
    units = [Unit(cmds, names, temp=cond == 'keyed' or cond.startswith(('tap:','tooth:'))) for names, cmds, cond in groups]
    default = model.values(seed)
    default.update(TEXT)
    default['mount'] = 'bore'
    suppressed = {name for names, _, cond in groups if not model.active(cond, default) for name in names}
    derived = [(n,e,u,'Nominal rack construction') for n,e,u in model.DERIVED]
    return Spec('timing-pulley', params, derived, units, {'Catalogue': Row(default, suppressed)}, rules, 'Timing pulley', first_values=False)


def rules(ids):
    def pc(name, op, value):
        return {'type':'parameter', 'parameter':name, 'operator':op, 'expression':str(value)}
    out = []
    for index, (names, _, condition) in enumerate(model.units()):
        if condition == 'always':
            continue
        if condition.startswith('tap:'):
            check = pc('tap', 'ne', condition.split(':')[1])
        elif condition.startswith('tooth:'):
            _, index, curved = condition.split(':')
            check = {'type':'any','conditions':[pc('teeth','le',index),pc('curved','ne',curved)]}
        else:
            check = pc(condition, 'eq', 0)
        for name in names:
            out.append({'id':f'feature-{index}-{len(out)}', 'name':f'Catalogue activation {name}', 'condition':check,
                        'effect':{'type':'drive_suppression', 'feature':ids[name], 'value':True}})
            out.append({'id':f'feature-{index}-{len(out)}', 'name':f'Catalogue activation inverse {name}',
                        'condition':{'type':'not','condition':check},
                        'effect':{'type':'drive_suppression', 'feature':ids[name], 'value':False}})
    for name, lo, hi in [('bore', None, None),
                         ('teeth', min(int(r['teeth']) for r in p.table('diameters')), max(int(r['teeth']) for r in p.table('diameters')))]:
        # Endpoints are derived from printed catalogue selections, not a promise
        # that every intermediate combination is orderable. The resolver checks
        # the complete availability tables before creating these overrides.
        if name == 'bore':
            ds = [float(d) for r in catalog.tables()['availability'] for d in r['allowed'].split('|')]
            lo, hi = min(ds), max(ds)
        out.append({'id':f'{name}-range', 'name':f'Catalogue {name} range', 'condition':{'type':'always'},
                    'effect':{'type':'parameter_range','parameter':name,'minimum':str(lo)+(' mm' if name=='bore' else ''),
                              'maximum':str(hi)+(' mm' if name=='bore' else '')}})
    return out


def build(out=HERE):
    pkg = Path(out)/'timing-pulley'
    # Keep the shared runtime's command-capture contract available to offline tests.
    original = shared.run
    shared.run = lambda cli, cmds, wd, src=None, save=None: run(cmds, src, save, wd)
    try:
        shared.build_model(spec(), pkg, sc.CLI)
    finally:
        shared.run = original


if __name__ == '__main__':
    (ROOT/'.lane/tmp').mkdir(parents=True, exist_ok=True)
    os.environ.setdefault('TMPDIR', str(ROOT/'.lane/tmp'))
    ap = argparse.ArgumentParser()
    ap.add_argument('--package-only', action='store_true')
    ap.add_argument('--out', type=Path, default=HERE)
    a = ap.parse_args()
    write_package(a.out/'timing-pulley')
    if not a.package_only:
        build(a.out)
