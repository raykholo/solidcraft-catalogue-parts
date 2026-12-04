"""Build finite catalogue configurations with independently suppressed feature groups.

No dimension is transcribed here: each group is built from the catalogue CSV.
The output .sc is produced by SolidCraft in CI.
"""
import sys, os
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime import registry
from runtime.parametric.kit import build_model
from runtime.table import read_csv

def main():
    gen=registry.Generator(HERE.parent)
    module=gen.module('follower')
    codes=list(module.ROWS)
    commands=[]; groups={}; features=[]
    for index,code in enumerate(codes):
        part,cmds=module.parse_build(code)
        names=[]
        for cmd in cmds:
            if cmd['command'].endswith('metadata.set'): continue
            par=cmd['params']
            if 'name' in par and cmd['command']!='component.create':
                par['name']=str(index)+' '+par['name']
            if cmd['command'].startswith('solid.'):
                names.append(par['name'])
            commands.append(cmd)
        groups[code]=names
        features.extend(names)
        commands.extend({'command':'timeline.suppress','params':{'feature':name,'suppressed':True}} for name in reversed(names))
    rows=[(code,{'suppress:'+name:name not in groups[code] for name in features}) for code in codes]
    pkg=HERE/HERE.parent.name
    build_model(pkg,pkg.name+'.sc',commands,[],features,rows,lambda ids:[],codes[0])
if __name__=='__main__': main()
