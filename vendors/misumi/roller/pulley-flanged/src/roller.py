"""Catalogue roller entry points."""
from pathlib import Path
from vendors.misumi.roller import model
TABLE=model.table(Path(__file__).resolve().parents[1])
Roller=model.Roller
def parse(code): return model.parse(code,TABLE)
def parse_build(code):
    part=parse(code)
    return part,model.commands(part)
