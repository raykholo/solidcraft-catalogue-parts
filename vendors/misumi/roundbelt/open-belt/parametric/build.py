"""Build on a worker only; uses the same geometry as the Python form."""
import sys, importlib.util
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric.kit import build_model,write_csv
spec=importlib.util.spec_from_file_location('roundbelt_model',HERE.parent/'src/belt.py')
belt=importlib.util.module_from_spec(spec);sys.modules[spec.name]=belt;spec.loader.exec_module(belt)
PKG=HERE/'belt'
def build():
    parts=[belt.parse(f"{belt.PREFIX}{d:g}-{float(r['min_length']):g}") for d,r in belt.ROWS.items()]
    seed=parts[0]
    build_model(PKG,'belt.sc',belt.commands(seed,True),['diameter','length'],[],
        [(f'{b.diameter:g}',{'param:diameter':f'{b.diameter:g} mm','param:length':f'{b.length:g} mm'}) for b in parts],lambda ids:[],f'{seed.diameter:g}')
if __name__=='__main__': build()
