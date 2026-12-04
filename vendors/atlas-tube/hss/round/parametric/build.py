"""Build the single native parameter-driven model on a SolidCraft worker."""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[5]
sys.path.insert(0,str(ROOT))
from runtime.registry import Generator
from runtime.sc import run_script
G=Generator(Path(__file__).resolve().parents[1])
S=G.module("section")
if __name__ == "__main__":
    out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
    run_script(S.commands(S.parse(next(iter(S.ROWS))),True),str(out),"hss")
