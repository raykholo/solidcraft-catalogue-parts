"""Compare every catalogue configuration with the Python reference and spec checks."""
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric.harness import Harness, main
from runtime.table import read_csv, num

def support(harness,res,code):
    rows={r['code']:r for r in read_csv(HERE/'coated-cam-follower'/'tables/sizes.csv')}
    row={k:num(v) for k,v in rows[res['configuration']].items()}
    return h.gen.module('follower').Part(code,row)
h=Harness(HERE.parent,HERE/'coated-cam-follower','coated-cam-follower.sc',support,[],[('C-CFFRUA3-10','C-CFFRUCS20-52'),('C-CFFRUCS20-52','C-CFFRUA3-10')],[])
if __name__=='__main__': main(h,'misumi.cam.coated-cam-follower',[])
