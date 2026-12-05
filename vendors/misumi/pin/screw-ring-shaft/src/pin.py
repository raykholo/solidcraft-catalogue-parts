"""Family binding for the shared catalogue implementation."""
from pathlib import Path
from vendors.misumi.pin import common
FOLDER=Path(__file__).resolve().parent.parent
ROWS=common.rows(FOLDER)
def parse(code): return common.parse(FOLDER,code)
def parse_build(code): return common.parse_build(FOLDER,code)
