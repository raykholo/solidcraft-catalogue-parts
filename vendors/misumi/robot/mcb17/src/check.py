"""Measure this series against its cited catalogue rows."""
from runtime.check import run_measure
from vendors.misumi.robot import spec
def check(part, sc, out): return spec.check(part, sc, out, run_measure)
