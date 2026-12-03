#!/usr/bin/env python3
"""Offline resolver, inverse and package-command parity for catalogue fixtures."""
import argparse,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[5]
sys.path.insert(0,str(ROOT))
from runtime import registry,fieldtemplate as ft
from runtime.package import Package,Refusal
from runtime.package_export.hiwin_bs_ballscrew import describe,code_with_options
from runtime.parametric import rhai
from vendors.hiwin.bs.ballscrew.src import housing as h


def main():
    a=argparse.ArgumentParser();a.add_argument('--rhai',action='store_true');a.add_argument('--only');args=a.parse_args()
    gen=registry.Generator(Path(__file__).resolve().parents[1])
    pkg=Path(__file__).resolve().parent/'fsw-ballscrew'
    templates=ft.load(pkg)
    declarative=Package({'id':'hiwin-bs-ballscrew','format':'solidcraft-generator/1',**describe(gen)['package']})
    assert not declarative.validate(),declarative.validate()
    count=0
    for c in gen.codes():
        if args.only and c.code!=args.only:continue
        code=code_with_options(c.code,c.opts)
        try:part,commands=gen.build(c.code,**c.opts)
        except ValueError as e:
            assert not c.valid,code
            expected=str(e)
            assert expected
            try:declarative.run(code)
            except Refusal:pass
            else:raise AssertionError(f'Package accepted {code}')
        else:
            assert c.valid,code
            _,actual=declarative.run(code)
            assert actual==commands,code
        if args.rhai:
            resolved=rhai(pkg,'resolve',templates.match(code)[1])
            if not c.valid:
                assert not resolved['ok'] and resolved['message']==expected,(code,resolved,expected)
            else:
                assert resolved['ok'],(code,resolved)
                v=resolved['value']
                assert v['properties']['description']==part.description,code
                assert v['configuration']==part.d['key'],code
                inverse=rhai(pkg,'fields',v['configuration'],v['parameters'])
                assert inverse['ok'],inverse
                second=rhai(pkg,'resolve',templates.match(templates.print(inverse['value']))[1])
                assert second['ok'] and second['value']==v,(code,second)
        count+=1
    assert count
    print(f'{count} fixtures passed'+(' including independent Rhai resolver and inverse' if args.rhai else ' (Python and declarative commands)'))

if __name__=='__main__':main()
