"""Build the single native parameter-driven model on a SolidCraft worker.

build.py [--out DIR]: the model is saved in the package folder; a copy of the command list and results goes to DIR."""
import argparse
import shutil
import sys
import tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))
from runtime.registry import Generator
from runtime.sc import run_script
PKG = Path(__file__).resolve().parent / "hss"
G = Generator(Path(__file__).resolve().parents[1])
S = G.module("section")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, help="build folder (default: a temporary folder)")
    a = ap.parse_args()
    out = a.out or Path(tempfile.mkdtemp())
    out.mkdir(parents=True, exist_ok=True)
    run_script(S.commands(S.parse(next(iter(S.ROWS))), True), str(out), "hss")
    built = out / "hss.sc"
    if built.is_file():
        PKG.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(built, PKG / "hss.sc")


if __name__ == "__main__":
    main()
