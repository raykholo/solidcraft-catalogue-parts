"""Data-only export of the catalogue sprocket command builder.

The guarantee gate in export() still requires real spec results before publishing.
"""
import math
import re
from . import table


def describe(gen):
    sp = gen.module('sprocket')
    parts = [sp.parse(c) for c in sp.SIZES]
    seed = next(p for p in parts if p.values['teeth'] == 35)
    names = list(seed.values)
    header = ['code'] + names + ['source', 'page', 'status', 'note']
    rows = [[p.code] + [p.values[n] for n in names] + [p.row[n] for n in ('source','page','status')] + ['Derived parameters from catalogue rows; fallback machining sizes and omitted tap positions are appearance, approximate.'] for p in parts]
    columns = dict(code='text', **{n:'number' for n in names}, source='text', page='text', status='text', note='text')
    variables = [{'name':n,'expr':'row.'+n} for n in names]
    variables += [dict(name='desc',expr='concat("MISUMI Economy sprocket ", code, "; S45C equivalent; nominal bore; tooth flanks, edge breaks and screw depth (appearance, approximate).")')]
    def expression(s):
        # Package trig uses degrees; the shared geometry uses mathematical radians.
        s = s.replace('sin(', 'sin(180/pi*').replace('cos(', 'cos(180/pi*')
        return '${'+s+'}'
    numeric = {'diameter','height','base','length','width','corner','position','direction','distance','points','depth'}
    def convert(x, numeric_value=False):
        if isinstance(x,list): return [convert(v,numeric_value) for v in x]
        if isinstance(x,str):
            if numeric_value:return expression(x)
            if x=='Sprocket':return '${code}'
        return x
    steps=[]; condition=None
    for c in sp.commands(seed,True):
        cmd,p = c['command'],c['params']
        if cmd in ('component.create','timeline.suppress'):continue
        name=p.get('name','')
        match=re.match(r'(?:Seat|Flank)(\d+) ',name) or re.match(r'Flank sketch (\d+)',name)
        if match:condition=f'teeth > {match[1]}'
        elif name in ('Hub neck','Hub','Bore'):condition=None
        elif name=='Keyway':condition='keyed == 1'
        elif name.startswith('Tap'):condition=f'keyed == 1 && msize == {name[3:].split("_")[0]}'
        step=dict(command=cmd,params={k:convert(v,k in numeric) for k,v in p.items()})
        if condition:step['when']=condition
        steps.append(step)
    steps += [dict(command='component.metadata.set',params=dict(component='${code}',part_number='${code}',description='${desc}',material='S45C equivalent')),
              dict(command='document.metadata.set',params=dict(values=dict(part_number='${code}',description='${desc}')))]
    return dict(package=dict(
        grammar=dict(alternatives=[[dict(field='code',enum=[p.code for p in parts])]],refuse=sp.REFUSAL),
        defaults=dict(pi=str(math.pi)),tables=dict(sizes=table(columns,['code'],header,rows)),
        lookups=[dict(table='sizes',**{'as':'row'},key=dict(code='code'))],
        vars=variables,steps=steps,insert=dict(component='${code}')),
        dimension_vars=names)


def sweep(rng,n):
    return ['C-SPA25B16-N-10','C-SPB06B17-S-10','C-SPA25A16-S-9','C-SPB20B9-S-20']
