"""Compare every catalogue configuration with the Python reference and spec checks."""
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric.harness import Harness, main
from runtime.table import read_csv, num

def support(harness,res,code):
    rows={r['code']:r for r in read_csv(HERE/'screw-bearing'/'tables/sizes.csv')}
    row={k:num(v) for k,v in rows[res['configuration']].items()}
    return h.gen.module('follower').Part(code,row)
h=Harness(HERE.parent,HERE/'screw-bearing','screw-bearing.sc',support,[],[('E-NTBG6-4','E-NTSBGT37-20'),('E-NTSBGT37-20','E-NTBG6-4')],[])
if __name__=='__main__': main(h,'misumi.cam.screw-bearing',[])
