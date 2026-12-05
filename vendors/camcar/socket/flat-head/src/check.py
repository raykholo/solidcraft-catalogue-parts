from runtime.check import run_measure
from runtime.camcar_socket import check as _check
def check(s,sc,out): return _check(s,sc,out,measure=run_measure)
