#!/usr/bin/env python3
"""End-to-end proof: every code of ../codes.txt through the field template, Rhai and the configured model, measured and spec-checked
against the Python generator (runtime/parametric/kit.py).

    SC_CLI=<solidcraft-cli> RHAI_RUN=<rhai-run binary> python3 run_codes.py --out DIR      (--rhai-only: no SolidCraft)
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4]))
from runtime.parametric import bearing_housing as pb, kit as pk

GEN = pb.gen(HERE, "lshape", "E-LBGLK6000ZZ-30",
             ["E-LBGLK", "E-LBGLK6000-30", "E-LBGLK6000ZZ-", "E-LBGLK6000ZZ-30-NA-KKC", "E-LBGLK9999ZZ-30"],
             ("E-LBGLK6000ZZ-25", "hc", "30 mm", "E-LBGLK6000ZZ-30"))

if __name__ == "__main__":
    pk.main(GEN)
