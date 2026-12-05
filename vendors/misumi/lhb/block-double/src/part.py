"""MISUMI Economy bearings with housings, block-double: tables in ../data, logic in runtime/bearing_housing.py (sources.toml S1)."""
from pathlib import Path
from runtime import bearing_housing as bh

FAMILY = bh.Family(Path(__file__).resolve().parents[1], "double")
ROWS = FAMILY.rows
CodeError = bh.CodeError


def parse(code):
    return FAMILY.parse(code)


def parse_build(code):
    s = parse(code)
    return s, bh.commands(s)
