from pathlib import Path
from vendors.misumi.cable.carrier import parse, commands

def parse_build(code):
    part = parse(code, Path(__file__).resolve().parents[1])
    return part, commands(part)
