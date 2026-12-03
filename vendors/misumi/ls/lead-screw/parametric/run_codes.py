#!/usr/bin/env python3
"""Independent Rhai resolution, both geometry builds, spec checks and rebuilds."""
import importlib
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric import kit as pk
sh=importlib.import_module('vendors.misumi.ls.lead-screw.src.lead_screw')

def part_from_result(runner,res,code):
    p=res['properties']
    return sh.Part(p['part_number'],p['d'],p['segments'],p['shape'],p['keyway'],p['support'],p['bearing'])

GEN=pk.Gen(gid='misumi.ls.lead-screw',sample='C-MTSR12-400',pkg=HERE/'ls-lead-screw',
    model='ls-lead-screw.sc',part_from_result=part_from_result,
    rebuilds=[('C-MTSR12-400','L','500 mm','C-MTSR12-500'),
              ('C-MTSRD16-400-T20-Q12-S20-E8-C10-J5-B10','L','500 mm','C-MTSRD16-500-T20-Q12-S20-E8-C10-J5-B10'),
              ('C-MTWK20-400-S50','L','500 mm','C-MTWK20-500-S50')],
    free_param='L',free_value='500 mm',blocked=[])

def python_message(code):
    try: sh.parse(code); return 'accepted'
    except ValueError as e: return str(e)

if __name__=='__main__':
    # kit's default parser adapter is specific to housing generators.
    pk.Runner.python_message=lambda self,code: python_message(code)
    pk.main(GEN)
