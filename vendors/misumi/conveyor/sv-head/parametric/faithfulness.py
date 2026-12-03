"""Convert proof results for the unmodified parametric verdict tool."""
import sys
from run_codes import GEN
from runtime.parametric import kit as pk
pk.write_faithfulness(sys.argv[1],sys.argv[2],GEN.gid,GEN.blocked)
