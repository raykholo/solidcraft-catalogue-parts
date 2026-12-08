from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric.harness import Harness, main
from runtime.registry import Generator
F=Generator(HERE.parent).module('frame')
def support(harness,result,code): return F.parse(code)
if __name__=='__main__':
    main(Harness(HERE.parent,HERE/'stepper-frame','stepper-frame.sc',support,[],[('NEMA17-40','NEMA23-56-D')],[]),'nema.stepper.frame',[])
