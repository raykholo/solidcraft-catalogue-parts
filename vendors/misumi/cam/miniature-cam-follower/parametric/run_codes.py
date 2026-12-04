"""Compare every catalogue configuration with the Python reference and spec checks."""
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric.harness import Harness, main
from runtime.table import read_csv, num

def support(harness,res,code):
    rows={r['code']:r for r in read_csv(HERE/'miniature-cam-follower'/'tables/sizes.csv')}
    row={k:num(v) for k,v in rows[res['configuration']].items()}
    return h.gen.module('follower').Part(code,row)
h=Harness(HERE.parent,HERE/'miniature-cam-follower','miniature-cam-follower.sc',support,[],[('C-CF2-4.5','C-CFS6-12'),('C-CFS6-12','C-CF2-4.5')],[])
if __name__=='__main__': main(h,'misumi.cam.miniature-cam-follower',[])
