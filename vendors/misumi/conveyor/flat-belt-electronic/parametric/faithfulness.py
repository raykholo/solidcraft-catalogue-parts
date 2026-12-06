import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[5]))
from runtime.parametric.results import write_faithfulness
write_faithfulness(sys.argv[1],sys.argv[2],'misumi.conveyor.flat-belt-electronic',[])
