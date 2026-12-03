"""Check every cited row through the shared roller spec checker."""
from runtime.check import run_measure
from vendors.misumi.roller import spec
def check(part,sc,out): return spec.check(part,sc,out,run_measure)
