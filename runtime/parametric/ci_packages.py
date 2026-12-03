"""A generator's packages for offline checks, including the ones its ci.sh only builds at CI time.

Most generators commit their package (parametric/<name>/generator.toml). Some write the manifest and tables at CI time:
build.py writes its one package in place (misumi.ls.lead-screw, misumi.cylinder.*), or writes one package per topology
under OUTDIR/packages (misumi.sprocket.roller-chain, whose ci.sh passes that folder on). `packages(generator, scratch)`
returns the package folders either way; built ones go under `scratch`, without SolidCraft (no .sc model).
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# python3 -c PACKAGE_ONLY BUILD_PY OUTDIR: a builder's package (manifest and tables, no SolidCraft) in OUTDIR/<name>,
# starting from the committed files of the package folder (generator.rhai)
PACKAGE_ONLY = """
import importlib.util, shutil, sys
from pathlib import Path
spec = importlib.util.spec_from_file_location("package_builder", sys.argv[1])
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)
target = Path(sys.argv[2]) / builder.PKG.name
shutil.copytree(builder.PKG, target)
builder.PKG = target
builder.write_package() if hasattr(builder, "write_package") else builder.build(package_only=True)
"""


def committed(generator):
    return sorted(p.parent for p in (generator.dir / "parametric").glob("*/generator.toml"))


def built_by_ci(generator):
    """True when ci.sh builds the generator's packages into OUTDIR/packages and passes that folder to the sweep."""
    return '"$O/packages"' in (generator.dir / "parametric/ci.sh").read_text()


def build(generator, scratch):
    """Build the packages ci.sh builds at CI time into `scratch`; return their folders."""
    scratch = Path(scratch)
    builder = generator.dir / "parametric/build.py"
    if built_by_ci(generator):
        command = [sys.executable, str(builder), "--tables-only", "--out", str(scratch)]
    else:
        command = [sys.executable, "-c", PACKAGE_ONLY, str(builder), str(scratch)]
    subprocess.run(command, cwd=ROOT, check=True, capture_output=True)
    found = sorted(p.parent for p in scratch.glob("*/generator.toml"))
    if not found:
        raise ValueError(f"{generator.id}: building the CI packages wrote no generator.toml")
    return found


def packages(generator, scratch):
    """The committed package, or the packages built at CI time (built into `scratch`)."""
    return committed(generator) or build(generator, scratch)
