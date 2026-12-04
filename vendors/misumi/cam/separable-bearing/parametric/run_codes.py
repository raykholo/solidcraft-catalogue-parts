"""Compare every catalogue configuration with the Python reference and spec checks."""
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric.harness import Harness, main
from runtime.table import read_csv, num

def support(harness,res,code):
    rows={r['code']:r for r in read_csv(HERE/'separable-bearing'/'tables/sizes.csv')}
    row={k:num(v) for k,v in rows[res['configuration']].items()}
    return h.gen.module('follower').Part(code,row)
h=Harness(HERE.parent,HERE/'separable-bearing','separable-bearing.sc',support,[],[('C-NASTZ6','C-NASTF12'),('C-NASTF12','C-NASTZ6')],[])
if __name__=='__main__': main(h,'misumi.cam.separable-bearing',[])
