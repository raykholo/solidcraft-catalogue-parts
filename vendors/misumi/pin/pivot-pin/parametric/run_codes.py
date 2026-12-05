"""Compare each catalogue code through the shared faithfulness harness."""
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric.harness import Harness, main

def support_from(h,res,code):
    return h.gen.module('pin').parse(code)

if __name__ == '__main__':
    h=Harness(HERE.parent,HERE/'pivot-pin','pivot-pin.sc',support_from,[],[
        ('C-HCDG3-8','C-CDG10-40'),('C-CDG10-40','C-HCDG8-25')],[])
    main(h,'misumi.pin.pivot-pin',[])
