"""Compare every code with Python; never relax the faithfulness verdict."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric import kit
from runtime.registry import Generator
G=Generator(HERE.parent)
def part(R,res,code):return G.build(code)[0]
GEN=kit.Gen(gid='thk.lmguide.sr',sample='SR25W2SSC0+1240LYP',pkg=HERE/'sr',model='sr.sc',part_from_result=part,
 rebuilds=[('SR20W2UUC1+1000LH','length','777 mm','SR20W2UUC1+777LH')],free_param='length',free_value='777 mm')
if __name__=='__main__':kit.main(GEN)
