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
    if mod.FAMILY == 'outer-ring-spacer':
        cmds = []
        def add(c, **kw): cmds.append({'command': c, 'params': kw})
        for n, v in [('D',6),('d',4),('L',5),('Lmin',1),('Lmax',50)]:
            add('parameters.add', name=n, expression=str(v), unit='mm')
        add('component.create', name='MISUMI outer-ring spacer')
        add('solid.cylinder', diameter='D', height='L', base=[0,0,0], axis='Z', operation='new', body_name='Spacer', name='Ring')
        add('solid.cylinder', diameter='d', height='L + 2 mm', base=[0,0,-1], axis='Z', operation='cut', targets=['Spacer'], name='Bore')
        rows = [(key, {'param:'+k:str(r[k]) for k in ['D','d','L','Lmin','Lmax']}) for key,r in mod.ROWS.items()]
        def rules(ids):
            always={'type':'all','conditions':[]}
            return [{'id':'length-range','name':'Catalogue length range','when':always,'then':[{'type':'parameter_range','parameter':'L','minimum':'Lmin','maximum':'Lmax'}]}]
        return kit.build_model(pkg, gen.dir.name+'.sc', cmds, ['D','d','L','Lmin','Lmax'], [], rows, rules, rows[0][0])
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
