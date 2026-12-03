#!/usr/bin/env python3
"""Strict shared Python/parametric geometry proof, including rolled fixtures."""
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric import kit as pk
from runtime import registry
from vendors.hiwin.bs.ballscrew.src import housing as h

def part_from_result(R,res,code):
    p=res['properties']
    return h.Ballscrew(p['part_number'],R.tables['nuts'][p['key']],p['length'],p['deviation'])

GEN=pk.Gen(gid='hiwin.bs.ballscrew',sample='1R16-5B1-FSW-300-300-0.018',pkg=HERE/'fsw-ballscrew',model='fsw-ballscrew.sc',part_from_result=part_from_result,
    rebuilds=[('1R16-5B1-FSW-300-300-0.018','length','500 mm','1R16-5B1-FSW-500-500-0.018')],
    free_param='length',free_value='500 mm')

class OptionRunner(pk.Runner):
    def __init__(self,g):
        super().__init__(g)
        original=self.gen
        class WithOptions:
            def __getattr__(self,name): return getattr(original,name)
            def codes(self):
                for c in original.codes():
                    yield registry.CodeLine(c.code+(' rolled' if c.opts.get('rolled') else ''),c.valid,{},c.note)
        self.gen=WithOptions()

if __name__=='__main__':
    pk.Runner=OptionRunner
    pk.main(GEN)
