#!/usr/bin/env python3
"""Offline acceptance/refusal and configuration coverage, using the real Rhai runner."""
from pathlib import Path
import itertools
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime import registry, fieldtemplate as ft
from runtime.parametric import rhai
from vendors.hiwin.ag.guideway.src import catalogue as cat, build
from vendors.hiwin.ag.guideway.parametric.build import model_commands, rules

pkg=HERE/'ag-guideway'
templates=ft.load(pkg)
g=registry.find('AG25C1R220/R220ZAPI')

def compare(code,valid):
    matched=templates.match(code)
    assert matched is not None,code
    result=rhai(pkg,'resolve',matched[1])
    try:
        part,commands=build.parse_build(code)
    except ValueError as e:
        assert not valid,code
        assert not result.get('ok'),(code,result)
        assert str(e)==result['message'],(code,str(e),result)
    else:
        assert valid,code
        assert result.get('ok'),(code,result)
        resolved=result['value']
        assert resolved['configuration']==part.model+'-'+part.x_mount+part.y_mount
        assert resolved['properties']['description']==part.description
        assert resolved['properties']['part_number']==part.code
        inverse=rhai(pkg,'fields',resolved['configuration'],resolved['parameters'])
        assert inverse.get('ok'),(code,inverse)
        printed=templates.print(inverse['value'])
        assert cat.parse(printed).code==part.code,(code,printed)
        for key,value in [('x_length',part.x_length),('y_length',part.y_length)]:
            assert float(resolved['parameters'][key].split()[0])==value
        assert len([c for c in commands if c['command']=='solid.box' and c['params']['operation']=='new'])==3

fixtures=g.codes()
for c in fixtures:compare(c.code,c.valid)
sweep=0
for model,x,y,pre,rails in itertools.product(cat.BLOCKS,'RT','RT',('Z0','ZA','ZB'),('I','II','III','IV')):
    length=280 if model[2:4]=='30' else 220
    code=f'{model}1{x}{length}/{y}{length}{pre}P{rails}'
    compare(code,True)
    sweep+=1
commands,columns,features,rows=model_commands()
assert len(rows)==20
assert len(features)==len(set(features))
for name,values in rows:
    enabled=[n for n in features if not values['suppress:'+n]]
    assert len(enabled)==4+(4 if name[4]=='H' else 2),(name,enabled)
assert len(rules({}))==6
print(f'{len(fixtures)} fixtures and {sweep} generated codes: exact Python/Rhai parity; 20 configurations validated')
