#!/usr/bin/env python3
"""Native parser proof with the same rolled build-option adapter as run_codes."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[5]))
from runtime.parametric import native_parse
from runtime.registry import CodeLine
original=native_parse.parse_row

def parse_row(package,line,refusals):
    code=line.code+(' rolled' if line.opts.get('rolled') else '')
    return original(package,CodeLine(code,line.valid,{},line.note),refusals)

if __name__=='__main__':
    native_parse.parse_row=parse_row
    native_parse.check_parse(sys.argv[1],sys.argv[2])
