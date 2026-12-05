import sys
from run_codes import GEN
from runtime.parametric import kit
kit.write_faithfulness(sys.argv[1],sys.argv[2],GEN.gid,GEN.blocked)
