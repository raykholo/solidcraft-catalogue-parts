"""Spec check: every published dimension of the built assembly against the data tables (runtime/bearing_housing.py check)."""
from runtime import bearing_housing as bh
from runtime.check import run_measure


def check(s, sc, out):
    return bh.check(s, sc, out, run_measure)
