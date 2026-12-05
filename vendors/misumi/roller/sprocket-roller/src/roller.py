from pathlib import Path
from vendors.misumi.roller import support
FOLDER = Path(__file__).resolve().parent.parent

def parse(code, **opts):
    return support.parse(FOLDER, code, **opts)

def parse_build(code, **opts):
    part = parse(code, **opts)
    return part, support.commands(part)[0]
