"""Build catalogue configurations; the spacer length remains a live parameter."""
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
PKG = HERE / HERE.parent.name
sys.path.insert(0, str(HERE.parents[4]))
from runtime import registry
from runtime.parametric import kit
from runtime.table import read_csv
from runtime.parametric.process import run_build


def build(out=None):
    out = Path(out) if out is not None else HERE
    pkg = out / HERE.parent.name
    gen = registry.Generator(HERE.parent)
    mod = gen.module('part')
    # Package metadata and tables are generated independently of host geometry.
    import importlib.util
    spec = importlib.util.spec_from_file_location('bearing_pkgfiles', HERE / 'pkgfiles.py')
    pf = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pf)
    pf.write(pkg, HERE.parent)
    if mod.FAMILY == 'inner-ring-spacer':
        first=next(iter(mod.ROWS.values()))
        cmds=[{'command':'parameters.add','params':{'name':k,'expression':str(first[k]),'unit':'mm'}} for k in ['D','d','L','Lmin','Lmax']]
        edge=str(mod.APPEARANCE['edge_break'])+' mm'
        stream=mod.commands(mod.Part('Spacer',first))
        for c in stream:
            if c['command']=='sketch.line':
                c['params']['points']=[['d/2 + min(0.1 mm, L/4, (D-d)/8)','0 mm'],['D/2 - min(0.1 mm, L/4, (D-d)/8)','0 mm'],['D/2','min(0.1 mm, L/4, (D-d)/8)'],['D/2','L - min(0.1 mm, L/4, (D-d)/8)'],['D/2 - min(0.1 mm, L/4, (D-d)/8)','L'],['d/2 + min(0.1 mm, L/4, (D-d)/8)','L'],['d/2','L - min(0.1 mm, L/4, (D-d)/8)'],['d/2','min(0.1 mm, L/4, (D-d)/8)']]
                c['params']['points']=[[v.replace('min(0.1 mm, L/4, (D-d)/8)',f'min({edge}, min(L/4, (D-d)/8))') for v in pt] for pt in c['params']['points']]
            if c['command'] not in ('component.metadata.set','document.metadata.set'): cmds.append(c)
        rows=[(key,{'param:'+k:str(r[k]) for k in ['D','d','L','Lmin','Lmax']}) for key,r in mod.ROWS.items()]
        def rules(ids):
            return [{'id':'length-range','name':'Catalogue length range','when':{'type':'all','conditions':[]},'then':[{'type':'parameter_range','parameter':'L','minimum':'Lmin','maximum':'Lmax'}]}]
        return kit.build_model(pkg,gen.dir.name+'.sc',cmds,['D','d','L','Lmin','Lmax'],[],rows,rules,rows[0][0])
    # Discrete nuts and screws have no free catalogue inputs: fixed configurations
    # retain each native command stream, including literal cosmetic-thread picks.
    cmds = [{'command':'component.create','params':{'name':'MISUMI '+gen.dir.name}}]
    features, states = [], []
    for index, (key,row) in enumerate(mod.ROWS.items()):
        stream = mod.commands(mod.Part(key,row))
        names = []
        for command in stream:
            if command['command'] in ('component.create','component.metadata.set','document.metadata.set'):
                continue
            kw = command['params']
            if 'name' in kw: kw['name'] = str(index)+' '+kw['name']
            if command['command'].startswith('solid.') or command['command']=='sketch.create':
                names.append(kw['name'])
            cmds.append(command)
        for name in reversed(names):
            cmds.append({'command':'timeline.suppress','params':{'feature':name,'suppressed':True}})
        features.extend(names)
        states.append((key,set(names)))
    rows=[(key,{'suppress:'+f:f not in active for f in features}) for key,active in states]
    return kit.build_model(pkg, gen.dir.name+'.sc', cmds, [], features, rows, lambda ids:[], states[0][0])


if __name__ == '__main__':
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('--out');a=ap.parse_args()
    build(a.out)
