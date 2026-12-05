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

GEN = pb.gen(HERE, "double", "E-LBGBW6200ZZ-30-30",
             ["E-LBGBW", "E-LBGBW6200-30-30", "E-LBGBW6200ZZ-30", "E-LBGBW6200ZZ-30-30-NA-KKC", "E-LBGBW9999ZZ-30-30"],
             ("E-LBGBW6200ZZ-30-25", "hc", "30 mm", "E-LBGBW6200ZZ-30-30"))

if __name__ == "__main__":
    pk.main(GEN)
