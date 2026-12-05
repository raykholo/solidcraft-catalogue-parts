"""Build the single parametric clamp pulley package on a worker."""
import sys,os,importlib.util
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[4];sys.path.insert(0,str(ROOT))
os.environ['TMPDIR']=str(ROOT/'.lane')
from runtime.parametric.kit import build_model
spec=importlib.util.spec_from_file_location('clamp_model',HERE.parent/'src/part.py')
part=importlib.util.module_from_spec(spec);sys.modules[spec.name]=part;spec.loader.exec_module(part)
PKG=HERE/'part'
def build():
    parts=[part.parse(c) for c in part.SIZES];seed=parts[0];values=seed.values|part.APPEARANCE
    cmds=[dict(command='parameters.add',params=dict(name=k,expression=str(v),unit='' if k=='groove' else 'mm')) for k,v in values.items()]+part.commands(seed,True)
    features=['Trapezoidal groove','U groove','U groove tangents']
    rows=[]
    for p in parts:
        vals={f'param:{k}':str(v) for k,v in (p.values|part.APPEARANCE).items()}
        vals.update({'suppress:Trapezoidal groove':not bool(p.values['groove']),'suppress:U groove':bool(p.values['groove']),'suppress:U groove tangents':bool(p.values['groove'])});rows.append((p.code,vals))
    def rules(ids):
        return [dict(id=f'groove{i}',name=f'groove{i}',condition=dict(type='parameter',parameter='groove',operator='eq',expression=str(i%2)),effect=dict(type='drive_suppression',feature=ids[features[i//2]],value=not bool(i%2) if i//2==0 else bool(i%2))) for i in range(6)]
    build_model(PKG,'part.sc',cmds,list(values),features,rows,rules,seed.code)
if __name__=='__main__':build()
