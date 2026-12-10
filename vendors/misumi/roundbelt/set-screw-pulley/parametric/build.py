"""Build one catalogue configuration model on a SolidCraft worker."""
import sys,importlib.util
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[4];sys.path.insert(0,str(ROOT))
from runtime.parametric.kit import build_model
spec=importlib.util.spec_from_file_location('pulley_model',HERE.parent/'src/part.py')
part=importlib.util.module_from_spec(spec);sys.modules[spec.name]=part;spec.loader.exec_module(part)
def build():
    parts=[part.parse(c) for c in part.SIZES];seed=parts[0];values=seed.values
    cmds=[dict(command='parameters.add',params=dict(name=k,expression=str(v),unit='' if k in ('groove','tap','key','slope','root3') else 'mm')) for k,v in values.items()]+part.commands(seed,True)
    suppressed={c['params']['feature']:c['params']['suppressed'] for c in cmds if c['command']=='timeline.suppress'}
    rows=[]
    for p in parts:
        vals={'param:'+k:str(v) for k,v in p.values.items()}
        vals.update({'suppress:'+c['params']['feature']:c['params']['suppressed'] for c in part.commands(p,True) if c['command']=='timeline.suppress'})
        rows.append((p.code,vals))
    build_model(HERE/'part','part.sc',cmds,list(values),list(suppressed),rows,lambda ids:[],seed.code)
if __name__=='__main__':build()
