"""Catalogue row checks, shared by all end families."""
from runtime.check import run_measure
from vendors.misumi.spline import checks
def check(part, sc, out):
    return checks.check(part, sc, out, run_measure)
