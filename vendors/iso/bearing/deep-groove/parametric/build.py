#!/usr/bin/env python3
"""Build a single parameter-driven envelope and its catalogue configurations."""
import csv
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4]))
from runtime.parametric.kit import build_model
from runtime.table import read_csv

PKG = HERE / 'deep-groove'
DATA = HERE.parent / 'data' / 'sizes.csv'


def unique_rows(rows):
    """The first row of each code. The catalogue prints some codes on two pages with identical dimensions (C-E6000 on 09-019 and
    09-020); the package table key must be unique, so the repeat is dropped here while data/sizes.csv keeps both rows."""
    seen, out = set(), []
    for r in rows:
        if r['code'] not in seen:
            seen.add(r['code']); out.append(r)
    return out


def write_table(rows=None):
    """Write the package table offline (no SolidCraft involved)."""
    (PKG / 'tables').mkdir(parents=True, exist_ok=True)
    rows = unique_rows(read_csv(DATA) if rows is None else rows)
    with (PKG / 'tables/sizes.csv').open('w') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n'); w.writeheader(); w.writerows(rows)
    (PKG / 'tables/designations.csv').write_text((HERE.parent / 'grammar/designations.csv').read_text())
    return rows


def build():
    PKG.mkdir(parents=True, exist_ok=True)
    rows = write_table()
    seed = next(r for r in rows if r['C'])
    params = {'bore': seed['d'], 'od': seed['D'], 'width': seed['B'], 'flange_d': seed['D1'], 'flange_c': seed['C'], 'corner': seed['r_min'] or '0', 'flanged': '1'}
    cmds = [dict(command='parameters.add', params=dict(name=k, expression=v, unit='' if k=='flanged' else 'mm')) for k,v in params.items()]
    cmds += [dict(command='component.create', params=dict(name='Bearing envelope')),
             dict(command='solid.cylinder', params=dict(diameter='od', height='width', base=[0,0,0], axis='Z', operation='new', name='Envelope', body_name='Bearing')),
             dict(command='solid.cylinder', params=dict(diameter='flange_d', height='flange_c', base=[0,0,'width - flange_c'], axis='Z', operation='join', targets=['Bearing'], name='Flange')),
             dict(command='solid.cylinder', params=dict(diameter='bore', height='width', base=[0,0,0], axis='Z', operation='cut', targets=['Bearing'], name='Bore'))]
    cmds.append(dict(command='solid.chamfer', params=dict(edges=[[float(seed['d'])/2,0,0],[float(seed['d'])/2,0,float(seed['B'])]], distance='corner', body='Bearing', name='Minimum bore corner chamfers')))
    configs = []
    for r in rows:
        if r['available'] != '1': continue
        v = {'bore':r['d'], 'od':r['D'], 'width':r['B'], 'flange_d':r['D1'] or r['D'], 'flange_c':r['C'] or r['B'], 'corner':r['r_min'] or '0', 'flanged':'1' if r['C'] else '0'}
        configs.append((r['code'], {**{'param:'+k:x for k,x in v.items()}, 'suppress:Flange':not bool(r['C']), 'suppress:Minimum bore corner chamfers': not bool(r['r_min'])}))
    def rules(ids):
        return [dict(id='corner-off', name='No printed corner', condition=dict(type='parameter', parameter='corner', operator='eq', expression='0 mm'), effect=dict(type='drive_suppression', feature=ids['Minimum bore corner chamfers'], value=True)), dict(id='corner-on', name='Printed minimum corner', condition=dict(type='parameter', parameter='corner', operator='gt', expression='0 mm'), effect=dict(type='drive_suppression', feature=ids['Minimum bore corner chamfers'], value=False)), dict(id='flange', name='Flange follows shape', condition=dict(type='parameter', parameter='flanged', operator='eq', expression='0'), effect=dict(type='drive_suppression', feature=ids['Flange'], value=True)),
                dict(id='flange-on', name='Flange enabled', condition=dict(type='parameter', parameter='flanged', operator='eq', expression='1'), effect=dict(type='drive_suppression', feature=ids['Flange'], value=False))]
    build_model(PKG, 'deep-groove.sc', cmds, list(params), ['Flange', 'Minimum bore corner chamfers'], configs, rules, configs[0][0])

if __name__ == '__main__':
    build()
