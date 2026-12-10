"""Spec check with the shared Economy linear shaft dimensions."""
from runtime.check import run_measure
from vendors.misumi.shaft import economy_shaft


def check(s, sc, out):
    return economy_shaft.check(s, sc, out, run_measure)
