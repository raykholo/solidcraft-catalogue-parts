"""Table-driven inch socket screws; all input dimensions are catalogue CSV cells."""
from pathlib import Path
from runtime.camcar_socket import parse as _parse, commands
DATA = Path(__file__).resolve().parents[1] / "data"
def parse(code): return _parse(DATA, code)
def parse_build(code):
    s = parse(code)
    return s, commands(s)
