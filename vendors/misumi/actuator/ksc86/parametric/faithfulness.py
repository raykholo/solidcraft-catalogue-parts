import sys
from runtime.parametric import kit as pk
from run_codes import GEN
pk.write_faithfulness(sys.argv[1],sys.argv[2],GEN.gid,GEN.blocked)
