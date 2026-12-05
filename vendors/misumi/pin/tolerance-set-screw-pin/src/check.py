"""Dimensional check with the shared harness measurement adapter."""
from vendors.misumi.pin import check_common
run_measure=check_common.run_measure
def check(s,sc,out):
    original=check_common.run_measure
    check_common.run_measure=run_measure
    try:return check_common.check(s,sc,out)
    finally:check_common.run_measure=original
