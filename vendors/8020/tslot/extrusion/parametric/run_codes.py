import importlib,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric import kit as pk
ext=importlib.import_module('vendors.8020.tslot.extrusion.src.ext')

def part_from_result(r,res,code):
    p=res['properties']
    return ext.Extrusion(p['part_number'],p['profile'],p['length_in'])

GEN=pk.Gen(gid='8020.tslot.extrusion',sample='1010-48',pkg=HERE/'extrusion',model='extrusion.sc',part_from_result=part_from_result,
    rebuilds=[('1010-48','length','927.1','1010-36.5')])
if __name__=='__main__': pk.main(GEN)
