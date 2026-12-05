"""Build two profile topologies with one catalogue configuration per ordering code."""
import sys, shutil
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric.kit import build_model
import importlib
pin = importlib.import_module('vendors.misumi.pin.pivot-pin.src.pin')
PKG = HERE / 'pivot-pin'

def build():
    PKG.mkdir(parents=True,exist_ok=True)
    (PKG/'tables').mkdir(exist_ok=True)
    shutil.copy(HERE.parent/'data/sizes.csv',PKG/'tables/sizes.csv')
    cols = ['D','L','m','N','d','T','H']
    cmds = []
    def add(c,**p): cmds.append({'command':c,'params':p})
    seed = pin.ROWS['C-HCDG8-25']
    for k in cols: add('parameters.add',name=k,expression=str(seed[k]),unit='mm')
    add('component.create',name='Pivot pin')
    # A single closed outline supports both topologies: T=0 makes a degenerate
    # shoulder. Separate sketches avoid relying on degenerate profile healing.
    profiles = {
        'Shouldered': [['-T',0],['L+N',0],['L+N','D/2'],['L+m','D/2'],['L+m','d/2'],['L','d/2'],['L','D/2'],[0,'D/2'],[0,'H/2'],['-T','H/2']],
        'Straight': [['-N',0],['L+N',0],['L+N','D/2'],['L+m','D/2'],['L+m','d/2'],['L','d/2'],['L','D/2'],[0,'D/2'],[0,'d/2'],['-m','d/2'],['-m','D/2'],['-N','D/2']],
    }
    for name,pts in profiles.items():
        add('sketch.create',plane='XY',name=name+' profile')
        add('sketch.line',points=pts,closed=True)
        add('sketch.finish')
        add('solid.revolve',axis='x',name=name,body_name='Pin')
        add('timeline.suppress',feature=name,suppressed=True)
    rows=[]
    for code,r in pin.ROWS.items():
        v={'param:'+k:str(r[k]) for k in cols}
        v.update({'suppress:Shouldered':not bool(r['T']),'suppress:Straight':bool(r['T'])})
        rows.append((code,v))
    build_model(PKG,'pivot-pin.sc',cmds,cols,list(profiles),rows,lambda ids:[],seed['code'])
    lines=['format = "solidcraft-generator/2"','id = "pivot-pin"','name = "MISUMI fixed-length pivot pins"','license = "CC0-1.0"','model = "pivot-pin.sc"', '', '[parameters]', 'raw = { type = "text" }', '', '[[template]]', "pattern = '{raw}'"]
    for code in pin.ROWS:
        lines += ['',f'[rows."{code}"]','source = "S1, MISUMI Thailand Economy catalogue 2025"','page = "10-005"','status = "needs_review"']
    from runtime.parametric.manifest import write_manifest
    write_manifest(PKG/'generator.toml','\n'.join(lines),{'raw':{'type':'text','min':1,'max':128,'escape':'[A-Za-z0-9._ /-]'}})

if __name__ == '__main__': build()
