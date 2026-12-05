"""Series-local entry points for the table-driven robot."""
from pathlib import Path
from vendors.misumi.robot import belt
FOLDER = Path(__file__).resolve().parents[1]
def parse(code): return belt.parse(FOLDER, code)
def parse_build(code): return belt.parse_build(FOLDER, code)
