"""Family binding for the shared Economy linear shaft implementation."""
from pathlib import Path
from vendors.misumi.shaft import economy_shaft

FAMILY = economy_shaft.Family(Path(__file__).resolve().parent.parent)
parse = FAMILY.parse
parse_build = FAMILY.parse_build
