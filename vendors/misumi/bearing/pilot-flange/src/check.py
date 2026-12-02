"""Measure the built geometry for every catalogue row in this family."""
from runtime.check import run_measure
from runtime.bearing_housing_check import check as check_housing

def check(part, sc, out):
    return check_housing(part, sc, out, run_measure)
