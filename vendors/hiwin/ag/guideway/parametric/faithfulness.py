#!/usr/bin/env python3
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[5]))
from runtime.parametric.results import write_faithfulness
write_faithfulness(sys.argv[1],sys.argv[2],'hiwin.ag.guideway',[])
