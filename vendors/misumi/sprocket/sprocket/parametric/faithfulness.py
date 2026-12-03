import sys
from run_codes import GEN
from runtime.parametric.kit import write_faithfulness
write_faithfulness(sys.argv[1],sys.argv[2],GEN.gid,GEN.blocked)
