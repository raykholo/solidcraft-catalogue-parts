"""Run the shared Python/parametric faithfulness proof for every catalogue row."""
import sys,importlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric.harness import Harness,main
mod=importlib.import_module('vendors.spirol.insert.'+HERE.parent.name+'.src.insert')
def support(res, code):
 return mod.Part(code,res['properties']['facts'])
# The callback signature is fixed by the shared harness.
def from_result(harness, res, code):
 return mod.Part(res['properties']['part_number'],{k:str(v) for k,v in res['properties']['facts'].items()})
h=Harness(HERE.parent,HERE/HERE.parent.name,HERE.parent.name+'.sc',from_result,[],[('INS50/2-56/.125EK', 'INS50/M8/.375AK'),('INS50/M8/.375AK', 'INS50/2-56/.125EK')],[])
main(h,'spirol.insert.'+HERE.parent.name,[])
