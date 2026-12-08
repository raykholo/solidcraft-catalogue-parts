"""Build a parameter driven model and catalogue configuration rows."""
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric import kit as pk
from runtime.registry import Generator
from runtime.parametric.stop_plate import write_resolver
G=Generator(HERE.parent); M=G.module('plate'); PKG=HERE/'package'; MODEL='stop-plate.sc'
# Arithmetic expression strings share the exact Python construction with the configured model.
class E(str):
    def __add__(a,b): return E(f'({a} + {b})')
    def __sub__(a,b): return E(f'({a} - {b})')
    def __mul__(a,b): return E(f'({a} * {b})')
    def __truediv__(a,b): return E(f'({a} / {b})')
    def __neg__(a): return E(f'(-{a})')
    def __radd__(a,b): return E(f'({b} + {a})')
    def __rsub__(a,b): return E(f'({b} - {a})')
    def __rmul__(a,b): return E(f'({b} * {a})')
def write_package():
    PKG.mkdir(exist_ok=True)
    write_resolver(PKG)
    rows=[]
    for code,d in M.ROWS.items():rows.append([code,*d.values(),M.parse(code).description])
    pk.write_csv(PKG/'tables/sizes.csv',['key',*next(iter(M.ROWS.values())).keys(),'description'],rows)
    lines=['format = "solidcraft-generator/2"','id = "misumi-ls-stop-plate-square-support"','name = "MISUMI Economy stop plate"','license = "CC0-1.0"',f'model = "{MODEL}"','','[parameters]','raw = { type = "text", min = 1, max = 128, escape = "[ -~]" }','','[[template]]',"pattern = '{raw}'"]
    for code in M.ROWS:lines.extend([f'[rows."{code}"]','source = "S1, sources.toml"',f'page = "{G.manifest["preview_code"]}: catalogue size table"','status = "needs_review"'])
    (PKG/'generator.toml').write_text('\n'.join(lines)+'\n')
def build():
    code=next(iter(M.ROWS));d=M.ROWS[code];columns=['dim_'+k for k in d]; const=['fixed_'+k for k in M.C]
    cmds=[]
    for k,v in d.items():cmds.append({'command':'parameters.add','params':{'name':'dim_'+k,'expression':str(v),'unit':'' if k in ('sin_angle','cos_angle') else 'mm'}})
    for k,v in M.C.items():cmds.append({'command':'parameters.add','params':{'name':'fixed_'+k,'expression':str(v),'unit':'' if k in ('sin_angle','cos_angle') else 'mm'}})
    cmds+=M.commands(M.parse(code),{k:E('dim_'+k) for k in d},{k:E('fixed_'+k) for k in M.C},body='Plate')
    rows=[(code,{'param:dim_'+k:str(v)+('' if k in ('sin_angle','cos_angle') else ' mm') for k,v in d.items()}) for code,d in M.ROWS.items()]
    pk.build_model(PKG,MODEL,cmds,columns,[],rows,lambda ids:[],code)
if __name__=='__main__':
    write_package()
    if '--package-only' not in sys.argv:build()
