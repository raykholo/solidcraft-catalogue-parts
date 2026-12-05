"""Family entry point; the catalogue is local to this generator."""
from pathlib import Path
from vendors.misumi.spline import common
DATA = Path(__file__).resolve().parent.parent / "data"
Spline = common.Spline
CodeError = common.CodeError
def parse(code):
    return common.parse(code, DATA)
def commands(part):
    return common.commands(part)
def parse_build(code):
    part = parse(code)
    return part, commands(part)
